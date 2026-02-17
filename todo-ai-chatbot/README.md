# AI Todo Chatbot

An AI-powered chatbot interface to manage todos using natural language commands. The system follows a stateless MCP server architecture, persists conversation and task state in a database, and provides a professional, modern UI using Next.js.

## Features

- Natural language task management (add, list, update, complete, delete tasks)
- Stateful conversations with AI assistant
- User authentication with Better Auth
- Responsive, modern UI built with Next.js and Tailwind CSS
- Persistent storage using Neon PostgreSQL and SQLModel
- MCP server architecture with FastAPI and OpenAI Agents SDK

## Tech Stack

- **Frontend**: Next.js, React, Tailwind CSS
- **Backend**: Python, FastAPI, OpenAI API
- **Database**: Neon PostgreSQL, SQLModel ORM
- **Authentication**: Better Auth
- **AI**: OpenAI GPT models for natural language processing

## Prerequisites

- Node.js (v16 or higher)
- Python (v3.8 or higher)
- PostgreSQL (or access to Neon PostgreSQL)
- OpenAI API key
- Git

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/todo-ai-chatbot.git
cd todo-ai-chatbot
```

### 2. Backend Setup

Navigate to the backend directory and set up the Python environment:

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Environment Variables

Create a `.env` file in the `backend` directory with the following variables:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/todo_chatbot

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Better Auth Configuration
AUTH_SECRET=your_auth_secret_here

# Application Configuration
APP_NAME=Todo AI Chatbot
DEBUG=True
```

#### Database Migration

Run the migration script to set up the database:

```bash
cd migrations
# Execute the SQL commands in 001-initial-schema.sql in your PostgreSQL database
```

### 3. Frontend Setup

Navigate to the frontend directory and install dependencies:

```bash
cd ../frontend  # From the project root
npm install
```

#### Environment Variables

Create a `.env.local` file in the `frontend` directory:

```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
NEXTAUTH_URL=http://localhost:3000
AUTH_SECRET=your_auth_secret_here
DATABASE_URL=postgresql://username:password@localhost:5432/todo_chatbot
```

### 4. Running the Application

#### Start the Backend Server

From the `backend` directory:

```bash
python main.py
```

The backend server will start on `http://localhost:8000`.

#### Start the Frontend Development Server

From the `frontend` directory:

```bash
npm run dev
```

The frontend will start on `http://localhost:3000`.

## Usage

1. Visit `http://localhost:3000` in your browser
2. Sign in using the authentication options
3. Use natural language commands to manage your tasks:
   - "Add a task to buy groceries"
   - "Show me all my tasks"
   - "Mark task 1 as complete"
   - "Delete the meeting task"
   - "Change task 1 to 'Call mom tonight'"
4. The AI assistant will process your commands and update your task list accordingly

## API Endpoints

- `POST /api/{user_id}/chat` - Process natural language commands and return AI responses

## Architecture

### Backend Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── models/                 # Database models (SQLModel)
│   ├── task_model.py
│   ├── conversation_model.py
│   └── message_model.py
├── tools/                  # MCP tools for task operations
│   ├── task_tools.py
│   └── conversation_tools.py
├── api/                    # API routes
│   └── chat_api.py
└── config/                 # Configuration files
    └── database.py
```

### Frontend Structure

```
frontend/
├── pages/                  # Next.js pages
│   ├── index.tsx           # Main chat interface
│   └── api/                # API routes
│       └── [userId]/chat.ts
├── components/             # React components
│   ├── Layout.tsx
│   └── AuthProvider.tsx
├── lib/                    # Utility functions
│   └── auth.ts
├── styles/                 # Global styles
│   └── globals.css
├── public/                 # Static assets
├── package.json
├── next.config.js
├── tailwind.config.js
└── postcss.config.js
```

## Deployment

### Backend Deployment

For production deployment of the backend:

1. Set up a production PostgreSQL database (Neon recommended)
2. Configure environment variables for production
3. Deploy using your preferred platform (Heroku, AWS, GCP, etc.)

### Frontend Deployment

The frontend can be deployed to:

- Vercel (recommended for Next.js apps)
- Netlify
- GitHub Pages
- Any static hosting service

## Testing

To run the system tests:

```bash
cd test
python system-test.py
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

If you encounter any issues or have questions, please file an issue in the GitHub repository.