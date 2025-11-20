package rabbitmq

import (
	"encoding/json"
	"fmt"
	"log"
	"time"

	amqp "github.com/rabbitmq/amqp091-go"
)

type Consumer struct {
	conn    *amqp.Connection
	channel *amqp.Channel
	queue   string
}

type Job struct {
	DocumentID int    `json:"document_id"`
	FilePath   string `json:"file_path"`
}

type JobHandler func(job Job) error

func NewConsumer(url, queueName string) (*Consumer, error) {
	// Connect to RabbitMQ with retry logic
	var conn *amqp.Connection
	var err error
	
	for i := 0; i < 5; i++ {
		conn, err = amqp.Dial(url)
		if err == nil {
			break
		}
		log.Printf("Failed to connect to RabbitMQ (attempt %d/5): %v", i+1, err)
		time.Sleep(time.Second * 5)
	}
	
	if err != nil {
		return nil, fmt.Errorf("failed to connect to RabbitMQ after retries: %w", err)
	}

	// Create channel
	channel, err := conn.Channel()
	if err != nil {
		conn.Close()
		return nil, fmt.Errorf("failed to open channel: %w", err)
	}

	// Declare queue
	_, err = channel.QueueDeclare(
		queueName,
		true,  // durable
		false, // delete when unused
		false, // exclusive
		false, // no-wait
		nil,   // arguments
	)
	if err != nil {
		channel.Close()
		conn.Close()
		return nil, fmt.Errorf("failed to declare queue: %w", err)
	}

	// Set QoS to process one message at a time
	err = channel.Qos(1, 0, false)
	if err != nil {
		channel.Close()
		conn.Close()
		return nil, fmt.Errorf("failed to set QoS: %w", err)
	}

	log.Printf("Connected to RabbitMQ, listening on queue: %s", queueName)

	return &Consumer{
		conn:    conn,
		channel: channel,
		queue:   queueName,
	}, nil
}

// Consume starts consuming messages from the queue
func (c *Consumer) Consume(handler JobHandler) error {
	msgs, err := c.channel.Consume(
		c.queue,
		"",    // consumer tag
		false, // auto-ack (we'll manually ack)
		false, // exclusive
		false, // no-local
		false, // no-wait
		nil,   // args
	)
	if err != nil {
		return fmt.Errorf("failed to register consumer: %w", err)
	}

	log.Println("Worker started, waiting for messages...")

	// Process messages
	for msg := range msgs {
		var job Job
		err := json.Unmarshal(msg.Body, &job)
		if err != nil {
			log.Printf("Error unmarshaling job: %v", err)
			msg.Nack(false, false) // Don't requeue invalid messages
			continue
		}

		log.Printf("Processing job for document ID: %d", job.DocumentID)

		// Process the job
		err = handler(job)
		if err != nil {
			log.Printf("Error processing job: %v", err)
			// Requeue the message for retry
			msg.Nack(false, true)
		} else {
			log.Printf("Successfully processed document ID: %d", job.DocumentID)
			msg.Ack(false)
		}
	}

	return nil
}

// Close closes the RabbitMQ connection
func (c *Consumer) Close() error {
	if c.channel != nil {
		c.channel.Close()
	}
	if c.conn != nil {
		return c.conn.Close()
	}
	return nil
}
