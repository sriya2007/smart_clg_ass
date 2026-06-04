# Frontend - Smart Campus Assistant

Modern React.js frontend for the Smart Campus Assistant AI platform.

## 📦 Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ChatInput.tsx         # Message input form
│   │   ├── Message.tsx           # Message display
│   │   ├── ConversationList.tsx  # Chat history
│   │   └── AgentStatus.tsx       # Agent monitoring
│   │
│   ├── pages/
│   │   ├── ChatPage.tsx          # Chat interface
│   │   └── DashboardPage.tsx     # Analytics dashboard
│   │
│   ├── services/
│   │   └── api.ts                # API client
│   │
│   ├── store/
│   │   └── chatStore.ts          # Zustand state
│   │
│   ├── App.tsx                   # Root component
│   ├── index.tsx                 # Entry point
│   └── index.css                 # Global styles
│
├── public/
│   └── index.html                # HTML template
│
├── package.json
├── tailwind.config.js
├── tsconfig.json
└── README.md
```

## 🚀 Quick Start

### Installation

```bash
npm install
```

### Development

```bash
npm start
```

Server runs on `http://localhost:3000`

### Building for Production

```bash
npm run build
```

## 🎨 Features

### Chat Page
- Real-time message display
- Conversation history
- Source citations
- Agent type indicators
- Responsive design

### Dashboard Page
- System analytics
- Agent usage statistics
- Performance metrics
- System status

### Components
- **ChatInput**: Message input with loading state
- **Message**: Message display with metadata
- **ConversationList**: Sidebar with conversation history
- **AgentStatus**: Real-time agent status display

## 🔌 API Integration

### Base URL

```typescript
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
```

### Main Functions

```typescript
// Query processing
chatAPI.processQuery(request)

// Conversation management
chatAPI.getConversations()
chatAPI.getConversation(id)
chatAPI.updateConversationTitle(id, title)
chatAPI.deleteConversation(id)

// System endpoints
systemAPI.healthCheck()
systemAPI.getAgentStatus()
systemAPI.getAnalytics()
```

## 🎨 Styling

Uses **Tailwind CSS** with custom configuration:

```javascript
// tailwind.config.js
theme: {
  extend: {
    colors: {
      primary: { /* Blue colors */ },
      secondary: { /* Purple colors */ }
    }
  }
}
```

## 📊 State Management

Using **Zustand** for global state:

```typescript
const useChatStore = create((set) => ({
  messages: [],
  conversations: [],
  isLoading: false,
  // ... actions
}));
```

## 🛠️ Configuration

### Environment Variables

```bash
REACT_APP_API_URL=http://localhost:8000
```

## 📦 Dependencies

### Core
- React 18.2
- React Router 6.14
- TypeScript 5.1

### Styling
- Tailwind CSS 3.3
- Lucide React 0.263

### State & API
- Zustand 4.3
- Axios 1.4

### UI Components
- React Markdown 8.0
- Recharts 2.7

## 🧪 Testing

```bash
npm test
```

## 🚀 Building

### Development Build

```bash
npm run build
```

### Production Optimization

The build is optimized with:
- Code splitting
- Tree shaking
- Minification
- CSS optimization

## 🌐 Browser Support

- Chrome/Edge (latest 2 versions)
- Firefox (latest 2 versions)
- Safari (latest 2 versions)

## 📱 Responsive Design

Breakpoints:
- Mobile: 320px+
- Tablet: 768px+
- Desktop: 1024px+

## 🔐 Security

- HTTPS only in production
- Secure cookies
- XSS protection
- CSRF tokens via API

## 📊 Performance

- Lazy loading components
- Code splitting by routes
- Image optimization
- Service workers (optional)

## 🆘 Troubleshooting

### API Connection Error

```typescript
// Check REACT_APP_API_URL in .env
console.log(process.env.REACT_APP_API_URL);
```

### Port Already in Use

```bash
# Use different port
PORT=3001 npm start
```

### Build Errors

```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

## 📖 Documentation

- [Main README](../README.md)
- [Architecture](../ARCHITECTURE.md)
- [Installation](../INSTALLATION.md)

## 📞 Support

For issues and questions, refer to the main project documentation.
