package pdf

import (
	"fmt"
	"os"
	"strings"

	"github.com/ledongthuc/pdf"
)

type Extractor struct{}

func NewExtractor() *Extractor {
	return &Extractor{}
}

// ExtractText extracts all text content from a PDF file
func (e *Extractor) ExtractText(filePath string) (string, error) {
	// Open PDF file
	f, r, err := pdf.Open(filePath)
	if err != nil {
		return "", fmt.Errorf("failed to open PDF: %w", err)
	}
	defer f.Close()

	var textBuilder strings.Builder
	totalPages := r.NumPage()

	// Extract text from each page
	for pageIndex := 1; pageIndex <= totalPages; pageIndex++ {
		page := r.Page(pageIndex)
		if page.V.IsNull() {
			continue
		}

		// Get text content from page
		text, err := page.GetPlainText(nil)
		if err != nil {
			// Log error but continue with other pages
			fmt.Fprintf(os.Stderr, "Warning: failed to extract text from page %d: %v\n", pageIndex, err)
			continue
		}

		textBuilder.WriteString(text)
		textBuilder.WriteString("\n")
	}

	content := textBuilder.String()
	if len(strings.TrimSpace(content)) == 0 {
		return "", fmt.Errorf("no text content extracted from PDF")
	}

	return content, nil
}
