import os
import speech_recognition as sr
import pyttsx3
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from vector_store import build_vector_db
from appointment_handler import save_appointment
from dotenv import load_dotenv
load_dotenv()  



class AIReceptionist:
    def __init__(self):
        """Initialize the AI Receptionist system"""
        # Initialize text-to-speech
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 165)

        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True

        # Load or build knowledge base
        self._initialize_knowledge_base()

    def _initialize_knowledge_base(self):
        """Load or build the vector database"""
        if not os.path.exists("data/chroma_db"):
            print("📚 Building knowledge base...")
            build_vector_db()

        try:
            # ✅ Use HuggingFace embeddings (lightweight, cloud-free)
            embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

            # Load vector database
            self.db = Chroma(
                persist_directory="data/chroma_db",
                embedding_function=embeddings
            )

            # ✅ Initialize Groq LLM
            self.llm = ChatGroq(
    model="openai/gpt-oss-120b",   # ✅ new Groq model
    temperature=0.7,
    groq_api_key=os.getenv("GROQ_API_KEY")
)


            # Create retriever
            self.retriever = self.db.as_retriever(search_kwargs={"k": 3})

            print("✅ Knowledge base loaded successfully (Groq connected)")
        except Exception as e:
            print(f"⚠️ Error initializing knowledge base: {e}")
            raise

    def answer_query(self, query):
        """Answer query using retrieval and LLM"""
        try:
            # Retrieve relevant documents
            docs = self.retriever.invoke(query)

            # Combine context
            context = "\n\n".join([doc.page_content for doc in docs])

            # Create prompt
            prompt = f"""
Based on the following context, answer the question. 
If you cannot answer based on the context, say so.

Context:
{context}

Question: {query}

Answer:
"""
            # ✅ Get response from Groq LLM
            response = self.llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            print(f"⚠️ Error in answer_query: {e}")
            return "I'm having trouble accessing that information right now."

    def speak(self, text):
        """Convert text to speech"""
        print(f"🤖: {text}")
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print(f"⚠️ Speech error: {e}")

    def listen(self, timeout=5, phrase_time_limit=10):
        """Capture microphone input"""
        with sr.Microphone() as source:
            print("🎤 Listening...")
            try:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                text = self.recognizer.recognize_google(audio)
                print(f"🧑: {text}")
                return text
            except sr.WaitTimeoutError:
                print("⏱️ Listening timed out")
                return ""
            except sr.UnknownValueError:
                print("❌ Could not understand audio")
                self.speak("I didn't catch that. Could you repeat?")
                return ""
            except sr.RequestError as e:
                print(f"⚠️ Speech recognition error: {e}")
                self.speak("I'm having trouble with speech recognition.")
                return ""
            except Exception as e:
                print(f"⚠️ Unexpected error: {e}")
                return ""

    def handle_appointment(self):
        """Handle appointment booking"""
        self.speak("Sure! I'd be happy to help you schedule an appointment.")

        # Get name
        self.speak("Please tell me your name.")
        name = self.listen()
        if not name:
            self.speak("I didn't get your name. Let's try again later.")
            return

        # Get email
        self.speak("Thank you. Now, please tell me your email address.")
        email = self.listen()
        if not email:
            self.speak("I didn't get your email. Let's try again later.")
            return

        # Save appointment
        try:
            save_appointment(name, email)
            self.speak(f"Perfect! I've recorded your appointment request, {name}. Someone will contact you at {email} shortly.")
        except Exception as e:
            print(f"⚠️ Error saving appointment: {e}")
            self.speak("I encountered an issue saving your appointment. Please try again later.")

    def handle_query(self, query):
        """Process user query"""
        q_lower = query.lower()

        # Exit
        if any(word in q_lower for word in ["exit", "quit", "goodbye", "bye"]):
            return False

        # Appointment
        if any(word in q_lower for word in ["appointment", "meeting", "schedule", "book"]):
            self.handle_appointment()
            return True

        # General queries
        try:
            self.speak("Let me check that for you.")
            response = self.answer_query(query)
            self.speak(response)
        except Exception as e:
            print(f"⚠️ Error processing query: {e}")
            self.speak("I'm sorry, I'm having trouble answering that right now.")
        return True

    def run(self):
        """
        Main conversational loop
        """
        self.speak("Hello! I'm your AI Receptionist. How can I assist you today?")

        while True:
            query = self.listen()
            if not query:
                continue

            if not self.handle_query(query):
                self.speak("Thank you for visiting. Have a wonderful day!")
                break

            # ✅ Add this small pause and prompt for next question
            self.speak("Is there anything else I can help you with?")



def main():
    """Entry point"""
    try:
        receptionist = AIReceptionist()
        receptionist.run()
    except KeyboardInterrupt:
        print("\n👋 Shutting down gracefully...")
    except Exception as e:
        print(f"⚠️ Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()
