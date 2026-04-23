# Chatify - AI-Powered Full-Stack Messaging Platform

Chatify is a comprehensive real-time messaging application designed with a focus on seamless user experience, robust security, and intelligent interaction. Built using the MERN stack, the platform integrates an AI Assistant powered by Groq and Llama 3 to provide users with an automated, intelligent chat companion.

## Core Features

- Real-time Messaging: Instant communication enabled by Socket.io for low-latency message delivery.
- AI Assistant: Integration with Groq Cloud (Llama 3 70B) providing high-performance, real-time AI interactions.
- Custom Authentication: Secure JWT-based authentication system for user management and session persistence.
- Presence Indicators: Live tracking of user online/offline status.
- Media Handling: Integration with Cloudinary for secure and optimized image uploads.
- Automated Communication: Automated welcome emails and notifications via Resend.
- Security and Reliability: API rate-limiting and security filtering provided by Arcjet.
- Modern UI/UX: Responsive and intuitive interface built with React, Tailwind CSS, and DaisyUI.

## Technical Architecture

- Frontend: React, Vite, Zustand for state management.
- Backend: Node.js, Express.js.
- Database: MongoDB with Mongoose ODM.
- Real-time: Socket.io for bidirectional communication.
- AI Service: Groq SDK with Llama 3.3 70B model.

## Environment Configuration

### Backend Setup

Create a `.env` file in the `/backend` directory with the following variables:

```env
PORT=3000
MONGO_URI=your_mongodb_connection_string
NODE_ENV=development
JWT_SECRET=your_jwt_secret

RESEND_API_KEY=your_resend_api_key
EMAIL_FROM=your_email_from_address
EMAIL_FROM_NAME=Chatify

CLIENT_URL=http://localhost:5173

CLOUDINARY_CLOUD_NAME=your_cloudinary_cloud_name
CLOUDINARY_API_KEY=your_cloudinary_api_key
CLOUDINARY_API_SECRET=your_cloudinary_api_secret

ARCJET_KEY=your_arcjet_key
ARCJET_ENV=development

GROQ_API_KEY=your_groq_api_key
```

## Installation and Execution

### Prerequisites
- Node.js (v20 or higher)
- MongoDB account
- Groq Cloud API key

### Running the Backend
1. Navigate to the backend directory: `cd backend`
2. Install dependencies: `npm install`
3. Start the development server: `npm run dev`

### Running the Frontend
1. Navigate to the frontend directory: `cd frontend`
2. Install dependencies: `npm install`
3. Start the development server: `npm run dev`
