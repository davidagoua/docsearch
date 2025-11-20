# DocSearch - Système de Recherche de Documents PDF

Un système complet de recherche de contenu dans des fichiers PDF utilisant FastAPI, Go, RabbitMQ, PostgreSQL et Meilisearch.

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   FastAPI   │────▶│   RabbitMQ   │────▶│  Go Worker  │
│   Backend   │     │  (Job Queue) │     │             │
└─────────────┘     └──────────────┘     └─────────────┘
       │                                         │
       │                                         │
       ▼                                         ▼
┌─────────────┐                         ┌─────────────┐
│  PostgreSQL │                         │ Meilisearch │
│ (Metadata)  │                         │  (Search)   │
└─────────────┘                         └─────────────┘
```

### Composants

- **FastAPI Backend** (Python) : API REST avec interface AlpineJS pour l'upload et la recherche
- **Go Worker** : Service asynchrone pour l'extraction de texte PDF
- **RabbitMQ** : File de messages pour la gestion des jobs
- **PostgreSQL** : Base de données pour les métadonnées des documents
- **Meilisearch** : Moteur de recherche full-text ultra-rapide

## 🚀 Démarrage Rapide

### Prérequis

- Docker et Docker Compose
- (Optionnel) Go 1.21+ et Python 3.11+ pour le développement local

### Installation

1. **Cloner le projet**
```bash
git clone <repository-url>
cd docsearch
```

2. **Créer le fichier d'environnement**
```bash
cp .env.example .env
```

3. **Démarrer tous les services**
```bash
docker-compose up -d
```

4. **Exécuter les migrations de base de données**
```bash
docker-compose exec backend alembic upgrade head
```

5. **Accéder à l'application**
- Interface web : http://localhost:8000
- API docs : http://localhost:8000/docs
- RabbitMQ Management : http://localhost:15672 (guest/guest)
- Meilisearch : http://localhost:7700

## 📖 Utilisation

### Upload d'un PDF

1. Ouvrez http://localhost:8000
2. Remplissez le formulaire avec :
   - Nom du document
   - Auteur
   - Fichier PDF
3. Cliquez sur "Télécharger"
4. Le document est sauvegardé et envoyé au worker pour indexation

### Recherche

1. Tapez votre requête dans la barre de recherche
2. Appuyez sur Entrée ou cliquez sur "Rechercher"
3. Les résultats s'affichent avec :
   - Nom du document
   - Auteur
   - Date d'upload
   - Extrait du contenu correspondant
   - Score de pertinence

## 🛠️ Développement

### Structure du Projet

```
docsearch/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── main.py         # Point d'entrée
│   │   ├── config.py       # Configuration
│   │   ├── models.py       # Modèles SQLAlchemy
│   │   ├── schemas.py      # Schémas Pydantic
│   │   ├── database.py     # Connexion DB
│   │   ├── rabbitmq.py     # Client RabbitMQ
│   │   ├── meilisearch_client.py
│   │   ├── routers/        # Endpoints API
│   │   ├── templates/      # Templates HTML
│   │   └── static/         # CSS, JS
│   ├── alembic/            # Migrations DB
│   ├── Dockerfile
│   └── requirements.txt
├── worker/                  # Go worker
│   ├── main.go             # Point d'entrée
│   ├── config/             # Configuration
│   ├── pdf/                # Extraction PDF
│   ├── search/             # Indexation Meilisearch
│   ├── rabbitmq/           # Consumer RabbitMQ
│   ├── Dockerfile
│   ├── go.mod
│   └── go.sum
├── docker-compose.yml
└── .env.example
```

### API Endpoints

#### Upload
```bash
POST /api/upload
Content-Type: multipart/form-data

Fields:
- file: PDF file
- name: Document name
- author: Author name
```

#### Search
```bash
GET /api/search?q=keyword&limit=20

Response:
{
  "query": "keyword",
  "results": [...],
  "total": 5,
  "processing_time_ms": 12
}
```

### Développement Local

#### Backend (FastAPI)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate sur Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Worker (Go)
```bash
cd worker
go mod download
go run main.go
```

## 🧪 Tests

### Vérifier les services
```bash
docker-compose ps
docker-compose logs backend
docker-compose logs worker
```

### Test d'upload via curl
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@sample.pdf" \
  -F "name=Test Document" \
  -F "author=John Doe"
```

### Test de recherche
```bash
curl "http://localhost:8000/api/search?q=keyword"
```

## 🔧 Configuration

Variables d'environnement principales (voir `.env.example`) :

- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` : Configuration PostgreSQL
- `RABBITMQ_USER`, `RABBITMQ_PASSWORD` : Configuration RabbitMQ
- `MEILI_MASTER_KEY` : Clé API Meilisearch
- `DATABASE_URL` : URL de connexion PostgreSQL
- `RABBITMQ_URL` : URL de connexion RabbitMQ
- `MEILISEARCH_URL` : URL Meilisearch

## 📊 Monitoring

### RabbitMQ Management UI
- URL : http://localhost:15672
- Credentials : guest/guest
- Voir les queues, messages, et statistiques

### Meilisearch Dashboard
- URL : http://localhost:7700
- Voir les index et documents indexés

### Logs
```bash
# Tous les services
docker-compose logs -f

# Service spécifique
docker-compose logs -f backend
docker-compose logs -f worker
```

## 🐛 Dépannage

### Le worker ne traite pas les PDFs
1. Vérifier que RabbitMQ est accessible
2. Vérifier les logs : `docker-compose logs worker`
3. Vérifier la queue dans RabbitMQ Management UI

### Recherche ne retourne aucun résultat
1. Vérifier que le document est indexé (champ `indexed=true` en DB)
2. Vérifier Meilisearch : http://localhost:7700
3. Attendre quelques secondes après l'upload

### Erreurs de connexion
1. Vérifier que tous les services sont démarrés : `docker-compose ps`
2. Vérifier les health checks : `docker-compose logs`
3. Redémarrer les services : `docker-compose restart`

## 📝 Licence

MIT

## 👥 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.
