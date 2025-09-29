# AuroraBid Frontend

A modern, AI-powered real-time bidding platform frontend built with React, TypeScript, and glassmorphism design principles.

## Features

- **Split-Screen Layout**: Clean separation of content with left-side selling points and right-side real-time data
- **Glassmorphism Design**: Semi-transparent panels with blur effects for a modern, premium feel
- **Smooth Animations**: Framer Motion powered scroll animations and dynamic effects
- **Real-Time Data**: Live metrics and bidding simulations
- **Interactive Demo**: Watch AI bidding algorithms work in real-time
- **Responsive Design**: Works perfectly on all device sizes

## Tech Stack

- **React 19** with TypeScript
- **Framer Motion** for animations
- **Recharts** for data visualization
- **Lucide React** for icons
- **CSS3** with custom glassmorphism effects

## Getting Started

### Prerequisites

- Node.js 16+ and npm

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm start
```

Open [http://localhost:3000](http://localhost:3000) to view it in the browser.

### Build

```bash
npm run build
```

Builds the app for production to the `build` folder.

## Project Structure

```
src/
├── components/           # Reusable UI components
│   ├── SplitScreenLayout.tsx    # Main layout component
│   ├── RealTimeMetrics.tsx      # Live data visualization
│   ├── BiddingDemo.tsx          # Interactive AI demo
│   ├── FeatureCard.tsx          # Feature showcase cards
│   └── ScrollIndicator.tsx      # Scroll hint component
├── pages/               # Page components
│   └── LandingPage.tsx         # Main landing page
├── styles/              # Global styles and themes
│   └── glassmorphism.css       # Glassmorphism design system
├── utils/               # Utility functions
└── hooks/               # Custom React hooks
```

## Design System

### Glassmorphism Classes

- `.glass` - Basic glass effect
- `.glass-card` - Interactive cards with hover effects
- `.glass-panel` - Large content panels
- `.glass-button` - Buttons with glass styling
- `.glass-nav` - Navigation bar styling

### Color Scheme

- Primary gradient: `#667eea` to `#764ba2`
- Accent gradient: `#f093fb` to `#f5576c`
- Glass effects use `rgba(255, 255, 255, 0.1)` with backdrop blur

## Key Components

### SplitScreenLayout
Responsive two-column layout that adapts to mobile screens.

### RealTimeMetrics
Displays live bidding metrics with animated charts and real-time updates.

### BiddingDemo
Interactive simulation showing AI bidding algorithms in action with play/pause controls.

## Backend Integration

The frontend is designed to work with the AuroraBid FastAPI backend. Key endpoints:

- `/api/v1/analytics` - Real-time metrics
- `/api/v1/bid` - Bidding operations
- `/api/v1/campaigns` - Campaign management

## Performance

- Optimized bundle size (~187KB gzipped)
- Lazy loading for components
- Efficient re-rendering with React hooks
- Smooth 60fps animations

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Contributing

1. Follow the existing code style
2. Use TypeScript for all new components
3. Implement proper error handling
4. Add animations for better UX
5. Maintain glassmorphism design consistency