package config

import (
	"os"
)

type Config struct {
	RabbitMQURL    string
	RabbitMQQueue  string
	MeilisearchURL string
	MeilisearchKey string
	MeilisearchIndex string
	DatabaseURL    string
}

func Load() *Config {
	return &Config{
		RabbitMQURL:      getEnv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/"),
		RabbitMQQueue:    getEnv("RABBITMQ_QUEUE", "pdf_processing"),
		MeilisearchURL:   getEnv("MEILISEARCH_URL", "http://localhost:7700"),
		MeilisearchKey:   getEnv("MEILISEARCH_KEY", "masterKey123456"),
		MeilisearchIndex: getEnv("MEILISEARCH_INDEX", "documents"),
		DatabaseURL:      getEnv("DATABASE_URL", "postgresql://docsearch:docsearch123@localhost:5432/docsearch"),
	}
}

func getEnv(key, defaultValue string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return defaultValue
}
