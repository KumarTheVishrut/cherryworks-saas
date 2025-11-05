# AP Automation Frontend

Next.js frontend for the Accounts Payable Automation SaaS platform.

## Quick Start

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will be available at http://localhost:3000

## Using Docker (Recommended)

From the root directory (`/home/vishy/cherryworks`):

```bash
# Start all services (frontend, backend, database)
docker-compose up -d

# Or for development with hot-reload
docker-compose -f docker-compose.dev.yml up -d
```

## Environment Variables

Create `.env.local` in the frontend directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm start` - Start production server
- `npm run lint` - Run ESLint

## Tech Stack

- Next.js 16 (App Router)
- TypeScript
- Tailwind CSS 4
- Zustand (State Management)
- Axios (HTTP Client)
