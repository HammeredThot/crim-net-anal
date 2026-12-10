# Criminal Network Analysis System - Frontend

## Overview

A React-based web interface for exploring and analyzing
synthetic criminal investigation datasets.

The frontend communicates with the FastAPI backend,
which retrieves and manages graph data in Neo4j.

## Technology Stack

- React
- JavaScript
- Vite
- CSS
- Fetch API
- ESLint

## Implemented Features

- Dashboard with investigation statistics
- Investigation case listing
- Case details and entity counts
- Entity search by name or ID
- Entity type filtering
- Entity properties and relationship details
- ZIP dataset upload
- Automatic case-list refresh after upload
- Loading indicators
- Error handling and retry mechanism
- Responsive application layout

## Project Structure

    frontend/
        src/
            components/
                CaseCard.jsx
                EntityDetails.jsx
                ErrorMessage.jsx
                Header.jsx
                LoadingSpinner.jsx
                Sidebar.jsx
            pages/
                Dashboard.jsx
                Cases.jsx
                CaseDetails.jsx
                EntitySearch.jsx
                Upload.jsx
            services/
                api.js
            App.jsx
            App.css
            index.css
            main.jsx
        package.json
        package-lock.json
        vite.config.js

## Installation

From the project root:

    cd frontend
    npm ci

## Development

Ensure Neo4j and the FastAPI backend are running.

Start the frontend:

    npm run dev

Development URL:

    http://localhost:5173

Backend API:

    http://127.0.0.1:8000

## Code Quality

Run ESLint:

    npm run lint

## Production Build

Generate optimized production files:

    npm run build

Preview the production build:

    npm run preview

Preview URL:

    http://localhost:4173

## API Integration

All frontend API requests are centralized in:

    src/services/api.js

Supported API operations:

- GET /cases
- GET /cases/{case_id}
- GET /entities
- GET /entities/{entity_id}
- GET /entities/{entity_id}/connections
- POST /upload

## Dataset Upload

The upload page accepts a unique case ID and a ZIP
archive containing the required node and relationship
CSV files.

The backend performs dataset validation, normalization
and transactional graph import.

Only synthetic or anonymized datasets are permitted.

## Current Limitations

- Network graph visualization is planned for Phase 7.
- Advanced graph analytics are not yet implemented.
- Authentication and authorization are not yet implemented.
- The API base URL is currently configured for local development.
- Navigation uses React state rather than URL-based routing.

## Ethical Use

This application is intended for educational purposes
and investigation decision support.

Relationships between entities do not establish criminal
involvement or guilt.
