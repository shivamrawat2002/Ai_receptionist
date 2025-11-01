🤖 AI Receptionist (Voice-Enabled Assistant)
The AI Receptionist is a voice-enabled intelligent assistant that listens to user speech, understands queries using a Groq large language model, retrieves relevant information from a local knowledge base, and replies back in natural speech. It can also schedule appointments by collecting basic user details through voice interaction. The system integrates speech recognition, retrieval-augmented generation (RAG), and Groq API to provide accurate and real-time conversational responses. This serves as a proof-of-concept for front-desk automation or enterprise AI assistants.

🚀 Features
Real-time voice-to-text and text-to-speech interaction

Retrieval-based intelligent question answering

Groq LLM integration for low-latency inference

Voice-based appointment booking and data storage

Modular architecture for easy updates and scaling

Offline knowledge base with Chroma vector store and HuggingFace embeddings

🧰 Requirements
Python 3.9 or above

Working microphone and speaker

Groq API key

⚙️ Installation
Bash

# 1. Clone the repository
git clone https://github.com/yourusername/ai-receptionist.git
cd ai-receptionist

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate          # For Windows
# or
source venv/bin/activate       # For Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add environment variables
echo GROQ_API_KEY=your_groq_api_key_here > .env

# 5. Ensure data folder exists
mkdir -p data/chroma_db
🧠 Working Mechanism
The system initializes the following components:

speech_recognition for converting voice to text.

pyttsx3 for generating spoken responses.

Chroma for persistent vector storage.

HuggingFaceEmbeddings (sentence-transformers/all-MiniLM-L6-v2) for embedding generation.

ChatGroq for LLM-based answer synthesis.

When a user speaks, their voice is captured and transcribed into text.

The transcribed text is passed to the retriever, which searches for relevant context from the vector database.

The context and query are sent to the Groq LLM (llama-3.1-70b-versatile or the latest supported model).

The LLM returns an intelligent, human-like answer that is spoken aloud using pyttsx3.

For queries mentioning “appointment,” the assistant collects the user’s name and email and stores them using appointment_handler.py.

🗂️ Project Structure
Bash

ai_receptionist/
│
├── app.py                   # Main AI Receptionist logic (voice + LLM integration)
├── vector_store.py          # Builds/loads Chroma vector database
├── appointment_handler.py   # Handles saving of appointment data
├── data/
│   └── chroma_db/           # Local vector database files
├── .env                     # Contains GROQ_API_KEY
├── requirements.txt
└── README.md
🧩 Key Components
Speech Recognition: Captures user voice and converts it to text using Google Speech API.

Text-to-Speech: Generates natural spoken output using pyttsx3.

Knowledge Base: A Chroma vector store populated with documents or FAQs for retrieval.

Embeddings: Sentence-transformer model for converting text into vector form.

LLM: Groq’s high-speed language model for reasoning and natural response generation.

Appointment Handler: Saves appointment information locally or in a database.

▶️ Running the Application
Bash

python app.py
Once started, you will hear:

Plaintext

🤖: Hello! I'm your AI Receptionist. How can I assist you today?
You can then speak your question, for example:

“Tell me about your services.”

“I want to book an appointment.”

“What are your office hours?”

The assistant will answer using retrieved knowledge or guide you through appointment booking.

###💡 Example Voice Interaction

Plaintext

🤖: Hello! I'm your AI Receptionist. How can I assist you today?
🧑: I want to book an appointment.
🤖: Sure! I'd be happy to help you schedule an appointment.
🤖: Please tell me your name.
🧑: Shivam Rawat.
🤖: Thank you. Now, please tell me your email address.
🧑: rawatshivam9041@gmail.com
🤖: Perfect! I've recorded your appointment request, Shivam. Someone will contact you shortly.
🧾 Environment Variables
Create a .env file in the project root:

Ini, TOML

GROQ_API_KEY=your_groq_api_key_here
🧪 Troubleshooting
Voice not speaking: Use the SAPI5 driver explicitly in Windows by setting pyttsx3.init(driverName='sapi5').

Model decommission error: Replace the Groq model name with the currently supported one (check Groq Console).

No microphone detected: Verify microphone permissions and default input device settings.

Vector DB errors: Delete data/chroma_db and rebuild it using build_vector_db().

📚 Future Enhancements
Wake-word activation (“Hey Receptionist”)

Streamed Groq responses for smoother speech output

Integration with Google Calendar or CRM APIs for real appointment scheduling

Web or desktop GUI interface for hybrid text/voice interaction

👨‍💻 Author
Shivam Rawat

📧 Email: rawatshivam9041@gmail.com

📍 Location: Gurugram, Haryana