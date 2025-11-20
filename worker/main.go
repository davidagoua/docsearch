package main

import (
	"database/sql"
	"fmt"
	"log"
	"os"
	"os/signal"
	"syscall"

	_ "github.com/lib/pq"

	"github.com/docsearch/worker/config"
	"github.com/docsearch/worker/pdf"
	"github.com/docsearch/worker/rabbitmq"
	"github.com/docsearch/worker/search"
)

func main() {
	log.Println("Starting PDF processing worker...")

	// Load configuration
	cfg := config.Load()

	// Initialize components
	pdfExtractor := pdf.NewExtractor()
	searchIndexer := search.NewIndexer(cfg.MeilisearchURL, cfg.MeilisearchKey, cfg.MeilisearchIndex)

	// Connect to database
	db, err := sql.Open("postgres", cfg.DatabaseURL)
	if err != nil {
		log.Fatalf("Failed to connect to database: %v", err)
	}
	defer db.Close()

	// Test database connection
	err = db.Ping()
	if err != nil {
		log.Fatalf("Failed to ping database: %v", err)
	}
	log.Println("Connected to database")

	// Create RabbitMQ consumer
	consumer, err := rabbitmq.NewConsumer(cfg.RabbitMQURL, cfg.RabbitMQQueue)
	if err != nil {
		log.Fatalf("Failed to create RabbitMQ consumer: %v", err)
	}
	defer consumer.Close()

	// Setup graceful shutdown
	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, syscall.SIGINT, syscall.SIGTERM)

	// Start consuming in a goroutine
	errChan := make(chan error, 1)
	go func() {
		errChan <- consumer.Consume(func(job rabbitmq.Job) error {
			return processJob(job, pdfExtractor, searchIndexer, db)
		})
	}()

	// Wait for shutdown signal or error
	select {
	case err := <-errChan:
		log.Fatalf("Consumer error: %v", err)
	case sig := <-sigChan:
		log.Printf("Received signal: %v, shutting down gracefully...", sig)
	}
}

func processJob(job rabbitmq.Job, extractor *pdf.Extractor, indexer *search.Indexer, db *sql.DB) error {
	log.Printf("Processing document ID %d from file: %s", job.DocumentID, job.FilePath)

	// Get document metadata from database
	var name, author string
	err := db.QueryRow("SELECT name, author FROM documents WHERE id = $1", job.DocumentID).Scan(&name, &author)
	if err != nil {
		return fmt.Errorf("failed to get document metadata: %w", err)
	}

	// Extract text from PDF
	content, err := extractor.ExtractText(job.FilePath)
	if err != nil {
		return fmt.Errorf("failed to extract PDF text: %w", err)
	}

	log.Printf("Extracted %d characters from document ID %d", len(content), job.DocumentID)

	// Index in Meilisearch
	err = indexer.IndexDocument(job.DocumentID, name, author, content)
	if err != nil {
		return fmt.Errorf("failed to index document: %w", err)
	}

	// Update indexed status in database
	_, err = db.Exec("UPDATE documents SET indexed = true WHERE id = $1", job.DocumentID)
	if err != nil {
		return fmt.Errorf("failed to update indexed status: %w", err)
	}

	log.Printf("Successfully indexed document ID %d", job.DocumentID)
	return nil
}
