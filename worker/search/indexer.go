package search

import (
	"fmt"

	"github.com/meilisearch/meilisearch-go"
)

type Indexer struct {
	client *meilisearch.Client
	index  string
}

type Document struct {
	ID         string `json:"id"`
	DocumentID int    `json:"document_id"`
	Name       string `json:"name"`
	Author     string `json:"author"`
	Content    string `json:"content"`
}

func NewIndexer(url, apiKey, indexName string) *Indexer {
	client := meilisearch.NewClient(meilisearch.ClientConfig{
		Host:   url,
		APIKey: apiKey,
	})

	return &Indexer{
		client: client,
		index:  indexName,
	}
}

// IndexDocument indexes a document's content in Meilisearch
func (i *Indexer) IndexDocument(documentID int, name, author, content string) error {
	// Create document for indexing
	doc := Document{
		ID:         fmt.Sprintf("doc_%d", documentID),
		DocumentID: documentID,
		Name:       name,
		Author:     author,
		Content:    content,
	}

	// Add document to index
	_, err := i.client.Index(i.index).AddDocuments([]Document{doc}, "id")
	if err != nil {
		return fmt.Errorf("failed to index document: %w", err)
	}

	return nil
}
