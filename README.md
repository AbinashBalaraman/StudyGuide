# SpeedFacts — AI Study Materials Generator

## Overview
SpeedFacts is a full-stack, AI-powered web application designed to automatically generate comprehensive PDF study guides. By leveraging Google's Gemini API, the platform dynamically synthesizes input data into structured, readable study materials featuring real-time content generation and seamless export capabilities.

## Architecture & Technology Stack
*   **Backend Framework**: Python, Flask
*   **AI Integration**: Google Gemini API
*   **Frontend**: Vanilla JavaScript, HTML5, CSS3, Bootstrap
*   **Document Processing**: Dynamic PDF Generation

## Core Features
*   **Automated Synthesis**: Deep text analysis and summarization using advanced LLMs via the Gemini API.
*   **Structured Output**: Generates hierarchical, clearly formatted study guides instantly.
*   **Real-Time Generation**: Streamed or immediate content generation for rapid study material creation.
*   **PDF Export**: Built-in functionality resolving HTML/CSS to standardized PDF layouts for offline use.

## Setup and Installation

### Prerequisites
*   Python 3.8+
*   Google Gemini API Key

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/AbinashBalaraman/StudyGuide.git
   cd StudyGuide
   ```
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your environment variables (create a `.env` file):
   ```env
   GEMINI_API_KEY=your_api_key_here
   FLASK_ENV=development
   ```
4. Run the Flask development server:
   ```bash
   python app.py
   ```

## Usage
Navigate to `http://127.0.0.1:5000` via your web browser. Input the subjects or source texts required, and the application will interact with the Gemini API to format and render your study materials, which can then be exported directly as PDF files.

## License
Provided for portfolio demonstration and educational purposes.