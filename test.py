# # import logging
# # import uuid
# # import asyncio
# # from enum import Enum
# # from dataclasses import dataclass, field
# # from typing import Optional, List, Dict, Any
# # import os
# # import yaml
# # from dotenv import load_dotenv
# # import json

# # from livekit.agents import JobContext, WorkerOptions, cli, RoomInputOptions
# # from livekit.agents.llm import function_tool
# # from livekit.agents import Agent, AgentSession
# # from livekit.agents import BackgroundAudioPlayer, AudioConfig, BuiltinAudioClip
# # from livekit.plugins import google, silero
# # from livekit.plugins import openai, noise_cancellation
# # from livekit import api

# # from fastapi import FastAPI, Request, Response
# # from fastapi.responses import JSONResponse
# # from fastapi.middleware.cors import CORSMiddleware

# # import openai as openai_client
# # from qdrant_client import QdrantClient
# # from qdrant_client.models import Filter, FieldCondition, MatchText, SearchParams


# # fastapi_app = FastAPI()

# # fastapi_app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["*"],
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )

# # with open("real_estate_prompt.yaml", encoding="utf-8") as fh:
# #     loaded_data = yaml.safe_load(fh)
# #     SYSTEM_PROMPT: str = loaded_data["system"]
# #     SYSTEM_GUARDRAILS: str = loaded_data["guardrails"]

# # logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
# # logger = logging.getLogger("acmevoice-agent1")
# # logger.setLevel(logging.INFO)

# # load_dotenv()
# # os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key.json"

# # LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
# # LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

# # if not LIVEKIT_API_KEY or not LIVEKIT_API_SECRET:
# #     raise RuntimeError("LIVEKIT_API_KEY and LIVEKIT_API_SECRET must be set as environment variables.")

# # CONFIG_PATH = "assistant_config.json"
# # DEFAULT_CONFIG = {
# #     "voice": "ar-XA-Chirp3-HD-Erinome",
# #     "language": "ar-XA",
# #     "speed": 1.0,
# #     "prompt": SYSTEM_PROMPT,
# #     "temperature": 0.7,
# #     "guardrails": SYSTEM_GUARDRAILS,
# #     "greeting": "Hello! Welcome to Jadara Real Estate. I'm Acmevoice, your AI assistant. Would you like to continue in English or Arabic?"
# # }

# # def load_config():
# #     """Load configuration from JSON file with error handling."""
# #     if not os.path.exists(CONFIG_PATH):
# #         logger.warning("Config file not found. Using defaults.")
# #         return DEFAULT_CONFIG.copy()
    
# #     try:
# #         with open(CONFIG_PATH, "r", encoding="utf-8") as f:
# #             data = f.read().strip()
# #             if not data:
# #                 logger.warning("Config file empty, using defaults")
# #                 return DEFAULT_CONFIG.copy()
            
# #             parsed = json.loads(data)
# #             if not parsed:
# #                 logger.warning("Config file has no values. Using defaults.")
# #                 return DEFAULT_CONFIG.copy()
            
# #             return {**DEFAULT_CONFIG, **parsed}
# #     except Exception as e:
# #         logger.error(f"Error loading config: {e}")
# #         return DEFAULT_CONFIG.copy()

# # def save_config(config):
# #     """Save configuration to JSON file with error handling."""
# #     try:
# #         with open(CONFIG_PATH, "w", encoding="utf-8") as f:
# #             json.dump(config, f, indent=2)
# #         logger.info("Configuration saved successfully")
# #     except Exception as e:
# #         logger.error(f"Error saving config: {e}")
# #         raise

# # @fastapi_app.get("/config")
# # async def get_config():
# #     """GET endpoint to retrieve current agent configuration."""
# #     try:
# #         return JSONResponse(content=load_config())
# #     except Exception as e:
# #         logger.error(f"Error getting config: {e}")
# #         return JSONResponse(content={"error": str(e)}, status_code=500)

# # @fastapi_app.post("/config")
# # async def update_config(request: Request):
# #     """POST endpoint to update agent configuration dynamically."""
# #     try:
# #         config_update = await request.json()
# #         current_config = load_config()
        
# #         for key, value in config_update.items():
# #             current_config[key] = value
        
# #         save_config(current_config)
# #         logger.info(f"Configuration updated: {config_update}")
# #         return JSONResponse(content={"status": "updated", "new_config": current_config})
# #     except Exception as e:
# #         logger.error(f"Error updating config: {e}")
# #         return JSONResponse(content={"error": str(e)}, status_code=500)

# # @fastapi_app.get("/getToken")
# # async def get_token(
# #     identity: Optional[str] = None,
# #     name: Optional[str] = None,
# #     room: Optional[str] = None
# # ):
# #     """Generate LiveKit access token for client connections."""
# #     try:
# #         if identity is None:
# #             identity = f"user-{uuid.uuid4()}"
# #         if name is None:
# #             name = "User"
# #         if room is None:
# #             room_name = f"room-{uuid.uuid4().hex[:8]}"
# #         else:
# #             room_name = room

# #         token = api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET) \
# #             .with_identity(identity) \
# #             .with_name(name) \
# #             .with_grants(api.VideoGrants(
# #                 room_join=True,
# #                 room=room_name,
# #                 can_publish=True,
# #                 can_subscribe=True,
# #                 can_publish_data=True
# #             ))
        
# #         jwt = token.to_jwt()
# #         logger.info(f"Token generated for identity={identity}, room={room_name}")
        
# #         return JSONResponse(content={
# #             "room": room_name,
# #             "token": jwt
# #         })
# #     except Exception as e:
# #         logger.error(f"Error generating token: {e}")
# #         return JSONResponse(content={"error": str(e)}, status_code=500)

# # class Language(Enum):
# #     ENGLISH = "english"
# #     ARABIC = "arabic"

# # @dataclass
# # class Note:
# #     id: str
# #     content: str
# #     timestamp: str

# # @dataclass
# # class UserData:
# #     ctx: JobContext
# #     notes: List[Note] = field(default_factory=list)
# #     user_name: Optional[str] = None
# #     language_preference: Language = Language.ENGLISH
# #     language_switch_lock: bool = False

# # QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "documents")

# # _qdrant_client = QdrantClient(
# #     url=os.getenv("QDRANT_URL"),
# # )

# # openai_client.api_key = os.getenv("OPENAI_API_KEY")

# # def _get_query_embedding(text: str) -> List[float]:
# #     """Generate vector embedding using OpenAI's embedding model."""
# #     resp = openai_client.embeddings.create(
# #         input=text,
# #         model="text-embedding-3-small"
# #     )
# #     return resp.data[0].embedding

# # @function_tool()
# # async def retrieve_info(query: str) -> str:
# #     """
# #     Search Qdrant knowledge base for relevant information.
    
# #     Strategy:
# #     1. Exact text match (fast)
# #     2. Semantic HNSW search (top-3 results)
# #     3. Returns concise snippets
# #     """
# #     try:
# #         logger.info(f"[Qdrant KB] Retrieving info for query: {query}")
        
# #         # Try exact text match first
# #         points, _ = await asyncio.to_thread(
# #             _qdrant_client.scroll,
# #             collection_name=QDRANT_COLLECTION,
# #             scroll_filter=Filter(
# #                 must=[FieldCondition(key="text", match=MatchText(text=query))]
# #             ),
# #             limit=1,
# #         )
        
# #         if points:
# #             exact = points[0].payload.get("text", "").strip()
# #             if exact:
# #                 logger.info("[Qdrant KB] Found exact match")
# #                 return f"{exact}\n\nSource: documents (exact match)"

# #         # Fallback to semantic search
# #         query_vec = await asyncio.to_thread(_get_query_embedding, query)
        
# #         results = await asyncio.to_thread(
# #             _qdrant_client.search,
# #             collection_name=QDRANT_COLLECTION,
# #             query_vector=query_vec,
# #             limit=3,
# #             search_params=SearchParams(
# #                 hnsw_ef=128,
# #                 exact=False
# #             ),
# #         )

# #         if not results:
# #             logger.info("[Qdrant KB] No relevant results found")
# #             return "No relevant results found in the knowledge base."

# #         snippets = []
# #         for r in results:
# #             txt = (r.payload or {}).get("text")
# #             if txt:
# #                 snippets.append(txt.strip())
        
# #         if not snippets:
# #             return "No relevant results found in the knowledge base."

# #         combined = "\n---\n".join(snippets)
# #         logger.info(f"[Qdrant KB] Found {len(snippets)} semantic matches")
# #         return f"{combined[:1200]}\n\nSource: documents (semantic HNSW)"
    
# #     except Exception as e:
# #         logger.error(f"[Qdrant KB] Error: {e}")
# #         return f"Error retrieving information: {e}"


# # async def should_use_knowledge_base(query: str) -> bool:
# #     """
# #     Intelligent query classifier using GPT-4o-mini.
# #     Determines if query requires KB search.
# #     """
# #     try:
# #         logger.info(f"[KB Classifier] Analyzing query: '{query}'")
        
# #         response = await asyncio.to_thread(
# #             openai_client.chat.completions.create,
# #             model="gpt-4o-mini",
# #             messages=[
# #                 {
# #                     "role": "system",
# #                     "content": """You are a query classifier for Jadara Real Estate AI assistant.

# # Your job: Determine if the user's query requires searching the knowledge base.

# # **Search KB (Reply "YES") when query is about:**
# # - Property listings, availability, locations
# # - Property details (price, size, features, amenities)
# # - Neighborhoods, areas, districts
# # - Payment terms, financing, policies
# # - Company information, services, procedures
# # - Specific questions about documents/listings
# # - Comparisons between properties

# # **Don't search KB (Reply "NO") when query is:**
# # - Greetings (Hello, Hi, Good morning)
# # - Thanks/Acknowledgments (Thank you, Okay, Sure)
# # - Clarifications (Can you repeat? What did you say?)
# # - Casual chat (How are you? Nice talking to you)
# # - Language switching requests
# # - Very short responses (Yes, No, Hmm)

# # **IMPORTANT:** 
# # - Reply ONLY with "YES" or "NO"
# # - Works for both English and Arabic
# # - When uncertain, prefer "YES"

# # Examples:
# # "What properties do you have in Al Khobar?" → YES
# # "Tell me about the villa on King Fahd Road" → YES
# # "ما هي العقارات المتاحة في الخبر؟" → YES
# # "Hello, how are you?" → NO
# # "Thank you" → NO"""
# #                 },
# #                 {
# #                     "role": "user",
# #                     "content": query
# #                 }
# #             ],
# #             temperature=0.1,
# #             max_tokens=5,
# #             timeout=5.0
# #         )
        
# #         answer = response.choices[0].message.content.strip().upper()
# #         needs_kb = (answer == "YES")
        
# #         if needs_kb:
# #             logger.info(f"[KB Classifier] ✅ NEEDS KB")
# #         else:
# #             logger.info(f"[KB Classifier] ❌ NO KB NEEDED")
        
# #         return needs_kb
        
# #     except asyncio.TimeoutError:
# #         logger.warning(f"[KB Classifier] TIMEOUT - defaulting to KB search")
# #         return True
# #     except Exception as e:
# #         logger.warning(f"[KB Classifier] ERROR: {e} - defaulting to KB search")
# #         return True


# # class AcmevoiceAgent(Agent):
# #     """
# #     Acmevoice AI Agent with Hybrid KB Integration.
    
# #     Architecture:
# #     - PRIMARY: OpenAI Realtime Model for voice conversations
# #     - SECONDARY: GPT-4o-mini classifier for KB query detection
# #     - KB: Qdrant vector database for RAG
    
# #     Workflow:
# #     1. User speaks → Realtime API transcribes
# #     2. GPT-4o-mini classifies query
# #     3. If needs KB → Search Qdrant → Inject context
# #     4. Realtime API responds
# #     """
    
# #     def __init__(self, config=None):
# #         if config is None:
# #             config = load_config()
        
# #         instructions = config.get("prompt", SYSTEM_PROMPT)
# #         guardrails = config.get('guardrails', SYSTEM_GUARDRAILS)
        
# #         if guardrails:
# #             instructions += f"\n\nGuardrails:\n{guardrails}"
        
# #         logger.info("Initializing AcmevoiceAgent with HYBRID KB")
        
# #         super().__init__(
# #             instructions=instructions,
# #             llm=openai.realtime.RealtimeModel(
# #                 modalities=["text", "audio"],
# #                 temperature=config.get("temperature", 0.8),
# #                 turn_detection={
# #                     "type": "server_vad",
# #                     "threshold": 0.5,
# #                     "prefix_padding_ms": 300,
# #                     "silence_duration_ms": 500,
# #                 },
# #             ),
# #             tts=google.TTS(
# #                 voice_name=config.get("voice", "ar-XA-Chirp3-HD-Erinome"),
# #                 language=config.get("language", "ar-XA"),
# #                 speaking_rate=config.get("speed", 1.0),
# #             ),
# #             vad=silero.VAD.load(
# #                 activation_threshold=1.2,
# #                 min_silence_duration=1.1
# #             ),
# #         )

# #     async def _set_language_directive(self, lang_pref: Language):
# #         """Update system prompt and TTS for language switching."""
# #         try:
# #             chat_ctx = self.chat_ctx.copy()
# #             chat_ctx.items = [i for i in chat_ctx.items if not (i.role == "system" and "respond in" in i.content.lower())]
            
# #             if lang_pref == Language.ARABIC:
# #                 chat_ctx.add_message(role="system", content="You should now respond in Arabic.")
# #                 self.tts.voice_name = "ar-XA-Chirp3-HD-Erinome"
# #                 self.tts.language = "ar-XA"
# #                 logger.info("Language switched to Arabic")
# #             else:
# #                 chat_ctx.add_message(role="system", content="You should now respond in English.")
# #                 self.tts.voice_name = "chirp3-en-US-Neural2-C"
# #                 self.tts.language = "en-US"
# #                 logger.info("Language switched to English")

# #             await self.update_chat_ctx(chat_ctx)
# #         except Exception as e:
# #             logger.error(f"Error setting language directive: {e}")

# #     async def on_enter(self):
# #         """Called when agent session starts."""
# #         try:
# #             logger.info("Agent session started")
            
# #             chat_ctx = self.chat_ctx.copy()
# #             config = load_config()
# #             dynamic_prompt = config.get("prompt", SYSTEM_PROMPT)
# #             guardrails = config.get("guardrails", SYSTEM_GUARDRAILS)
            
# #             full_prompt = dynamic_prompt
# #             if guardrails:
# #                 full_prompt += f"\n\nGuardrails:\n{guardrails}"
            
# #             if not any(i.role == "system" and dynamic_prompt in i.content for i in chat_ctx.items):
# #                 chat_ctx.add_message(role="system", content=full_prompt)
# #                 await self.update_chat_ctx(chat_ctx)
# #                 logger.info("System prompt added")

# #             greet = config.get("greeting", DEFAULT_CONFIG["greeting"])
# #             await self.session.say(greet, allow_interruptions=True)
# #             logger.info(f"Greeting sent: {greet}")
            
# #             chat_ctx.add_message(role="assistant", content=greet)
# #             await self.update_chat_ctx(chat_ctx)
# #         except Exception as e:
# #             logger.error(f"Error in on_enter: {e}", exc_info=True)

# #     async def on_transcript(self, segment):
# #         """Enhanced transcript handler with intelligent KB retrieval."""
# #         try:
# #             ud = self.session.userdata
            
# #             if ud.language_switch_lock:
# #                 await super().on_transcript(segment)
# #                 return
            
# #             lang_code = (segment.language or "").lower()
# #             transcript_text = segment.text.strip()
# #             logger.info(f"[Transcript] 🎤 User: '{transcript_text}' | Lang: {lang_code}")

# #             # KB retrieval logic
# #             word_count = len(transcript_text.split())
            
# #             if word_count >= 3:
# #                 logger.info(f"[KB Pipeline] Starting classification ({word_count} words)")
                
# #                 needs_kb = await should_use_knowledge_base(transcript_text)
                
# #                 if needs_kb:
# #                     logger.info(f"[KB Pipeline] KB search triggered")
                    
# #                     try:
# #                         logger.info(f"[KB Retrieval] Searching Qdrant...")
# #                         kb_result = await retrieve_info(transcript_text)
                        
# #                         if kb_result and "No relevant results" not in kb_result and "Error retrieving" not in kb_result:
# #                             logger.info(f"[KB Retrieval] ✅ SUCCESS ({len(kb_result)} chars)")
# #                             logger.info(f"[KB Retrieval] Preview: {kb_result[:200]}...")
                            
# #                             chat_ctx = self.chat_ctx.copy()
# #                             chat_ctx.add_message(
# #                                 role="system",
# #                                 content=f"""[KNOWLEDGE BASE INFORMATION]

# # The following information was retrieved from our knowledge base:

# # {kb_result}

# # INSTRUCTIONS:
# # - Use this information to provide accurate answers
# # - Cite "our knowledge base" when using this info
# # - Keep responses natural and conversational
# # - Prefer specific details from KB over general knowledge"""
# #                             )
# #                             await self.update_chat_ctx(chat_ctx)
# #                             logger.info("[KB Pipeline] ✅ KB context added")
# #                         else:
# #                             logger.info(f"[KB Retrieval] ⚠️ NO RESULTS")
# #                             logger.info("[KB Pipeline] Using general knowledge")
# #                     except Exception as e:
# #                         logger.error(f"[KB Retrieval] ❌ FAILED: {e}", exc_info=True)
# #                         logger.info("[KB Pipeline] Continuing without KB")
# #                 else:
# #                     logger.info(f"[KB Pipeline] ⏭️ SKIPPED - casual chat")
# #             else:
# #                 logger.info(f"[KB Pipeline] ⏭️ SKIPPED - too short ({word_count} words)")

# #             # Language detection
# #             if lang_code.startswith("ar") and ud.language_preference != Language.ARABIC:
# #                 if any('\u0600' <= char <= '\u06FF' for char in transcript_text):
# #                     logger.info("[Language] 🌍 Switching to ARABIC")
# #                     ud.language_switch_lock = True
# #                     ud.language_preference = Language.ARABIC
# #                     await self._set_language_directive(Language.ARABIC)
# #                     await self.session.say("حسنًا، الآن سنتحدث باللغة العربية.", allow_interruptions=True)
# #                     await asyncio.sleep(1)
# #                     ud.language_switch_lock = False

# #             elif lang_code.startswith("en") and ud.language_preference != Language.ENGLISH:
# #                 logger.info("[Language] 🌍 Switching to ENGLISH")
# #                 ud.language_switch_lock = True
# #                 ud.language_preference = Language.ENGLISH
# #                 await self._set_language_directive(Language.ENGLISH)
# #                 await self.session.say("Sure, I'll continue in English.", allow_interruptions=True)
# #                 await asyncio.sleep(1)
# #                 ud.language_switch_lock = False

# #             await super().on_transcript(segment)
# #         except Exception as e:
# #             logger.error(f"[Transcript] ❌ ERROR: {e}", exc_info=True)
# #             await super().on_transcript(segment)


# # async def entrypoint(ctx: JobContext):
# #     """Main entrypoint for the agent worker."""
# #     try:
# #         logger.info("Connecting to room...")
# #         await ctx.connect()
# #         logger.info("Connected successfully")
        
# #         background_audio = BackgroundAudioPlayer(
# #             ambient_sound=AudioConfig(BuiltinAudioClip.OFFICE_AMBIENCE, volume=1.5),
# #             thinking_sound=[
# #                 AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=0.8),
# #                 AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=0.7),
# #             ],
# #         )
        
# #         session = AgentSession(
# #             userdata=UserData(ctx=ctx),
# #             preemptive_generation=True,
# #         )
        
# #         logger.info("Starting agent session...")
        
# #         await session.start(
# #             agent=AcmevoiceAgent(),
# #             room=ctx.room,
# #             room_input_options=RoomInputOptions(
# #                 noise_cancellation=noise_cancellation.BVCTelephony(), 
# #             ),
# #         )
        
# #         try:
# #             await background_audio.start(room=ctx.room, agent_session=session)
# #             logger.info("Background audio started")
# #         except Exception as e:
# #             logger.warning(f"Failed to start background audio: {e}")
        
# #         try:
# #             await session.wait_for_completion()
# #         finally:
# #             try:
# #                 await background_audio.aclose()
# #                 logger.info("Background audio stopped")
# #             except Exception as e:
# #                 logger.warning(f"Error stopping background audio: {e}")
                
# #     except Exception as e:
# #         logger.error(f"Error in entrypoint: {e}", exc_info=True)
# #         raise


# # if __name__ == "__main__":
# #     import threading
# #     import uvicorn

# #     def run_fastapi():
# #         uvicorn.run(
# #             fastapi_app,
# #             host="0.0.0.0",
# #             port=int(os.getenv("PORT", 9000)),
# #             log_level="info"
# #         )

# #     threading.Thread(target=run_fastapi, daemon=True).start()
# #     logger.info("FastAPI server started on port 9000")
# #     logger.info("Available endpoints: /getToken, /config (GET/POST)")

# #     room_name = os.getenv("ROOM_NAME", "realestate-room")
# #     agent_identity = os.getenv("AGENT_IDENTITY", f"real-estate-collect-{uuid.uuid4().hex[:8]}")

# #     logger.info(f"Starting agent: room={room_name}, identity={agent_identity}")

# #     cli.run_app(
# #         WorkerOptions(
# #             entrypoint_fnc=entrypoint,
# #         )
# #     )









# import logging  
# import uuid  
# import asyncio 
# from enum import Enum
# from dataclasses import dataclass, field
# from typing import Optional, List, Dict, Any
# import os  
# from dotenv import load_dotenv 
# import json
# import aiohttp

# import urllib.parse
# from pymongo import MongoClient
# from datetime import datetime, timezone

# from livekit.agents import JobContext, WorkerOptions, cli, RoomInputOptions
# from livekit.agents import Agent, AgentSession
# from livekit.agents.llm import function_tool  
# from livekit.agents import BackgroundAudioPlayer, AudioConfig, BuiltinAudioClip  
# from livekit.plugins import google, silero  
# from livekit.plugins import openai, noise_cancellation  
# from livekit import api  

# from fastapi import FastAPI, Request, Response
# from fastapi.responses import JSONResponse
# from fastapi.middleware.cors import CORSMiddleware

# import openai as openai_client
# import google.generativeai as genai

# from qdrant_client import QdrantClient
# from qdrant_client.models import Filter, FieldCondition, MatchText, MatchValue, SearchParams

# def _now_iso_utc() -> str:  # Return current UTC time in ISO format
#     return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

# def _hms(total_seconds: int) -> str:  # Convert seconds to HH:MM:SS format
#     h, rem = divmod(total_seconds, 3600)
#     m, s = divmod(rem, 60)
#     return f"{h:02d}:{m:02d}:{s:02d}"

# fastapi_app = FastAPI()

# fastapi_app.add_middleware(  # Enable CORS for web client requests
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # All configuration including prompts and guardrails come from MongoDB only

# logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
# logger = logging.getLogger("acmevoice-agent1")
# logger.setLevel(logging.INFO)

# load_dotenv()  # Load environment variables from .env file
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key.json"  # Google TTS credentials

# LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
# LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

# # Gemini API Configuration for embeddings (must match acmevoice_generic_backend)
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# if GEMINI_API_KEY:
#     genai.configure(api_key=GEMINI_API_KEY)
#     logger.info("Gemini API configured for embeddings")
# else:
#     logger.warning("⚠️ GEMINI_API_KEY not set - KB embeddings will fail!")

# if not LIVEKIT_API_KEY or not LIVEKIT_API_SECRET:  # Validate LiveKit credentials
#     raise RuntimeError("LIVEKIT_API_KEY and LIVEKIT_API_SECRET must be set as environment variables.")

# # MongoDB Configuration - Use environment variables from .env
# # Supports both individual credentials and MONGODB_URI
# DB_USERNAME = os.getenv("DB_USERNAME", "admin")
# DB_PASSWORD = os.getenv("DB_PASSWORD", "AcmeaiPharma@123")
# DB_HOST = os.getenv("DB_HOST", "203.0.113.10")
# DB_PORT = os.getenv("DB_PORT", "27017")
# DB_NAME = os.getenv("DB_NAME", "acmevoice_db")  # Database name for sessions
# # AGENTS_DB_NAME defaults to DB_NAME to ensure both services use the same database
# AGENTS_DB_NAME = os.getenv("AGENTS_DB_NAME", os.getenv("DB_NAME", "acmevoice_db"))  # Database name for agents (must match acmevoice_generic_backend)
# MONGO_AUTHDB = os.getenv("MONGO_AUTHDB", "admin")
# MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "acmevoice_sessions")

# # Try to use MONGODB_URI from environment, otherwise construct from individual credentials
# MONGODB_URI = os.getenv("MONGODB_URI")
# if MONGODB_URI:
#     # Parse the URI to check if it has a database name
#     # Format: mongodb://user:pass@host:port/dbname?authSource=admin
#     # Or: mongodb://user:pass@host:port/?authSource=admin (no database)
    
#     # Check if URI has a database name (after the last / and before ?)
#     if '@' in MONGODB_URI:
#         # Split at @ to get credentials and host/db part
#         parts_after_at = MONGODB_URI.split('@', 1)[1]
#         if '/' in parts_after_at:
#             # Split host:port and dbname?query
#             host_and_rest = parts_after_at.split('/', 1)
#             if len(host_and_rest) == 2:
#                 host_port = host_and_rest[0]
#                 db_and_query = host_and_rest[1]
#                 # Check if db_and_query starts with ? (no database name)
#                 if db_and_query.startswith('?'):
#                     # No database name, add it
#                     query_part = db_and_query
#                     credentials_part = MONGODB_URI.split('@')[0]
#                     MONGO_URI = f"{credentials_part}@{host_port}/{DB_NAME}{query_part}"
#                 else:
#                     # Database name exists, extract it
#                     db_part = db_and_query.split('?')[0]
#                     if db_part:
#                         DB_NAME = db_part
#                     MONGO_URI = MONGODB_URI
#         else:
#             # No / after @, add database name
#             credentials_part = MONGODB_URI.split('@')[0]
#             MONGO_URI = f"{credentials_part}@{parts_after_at}/{DB_NAME}?authSource={MONGO_AUTHDB}"
#     else:
#         # Invalid URI format, construct from credentials
#         _u = urllib.parse.quote_plus(DB_USERNAME)
#         _p = urllib.parse.quote_plus(DB_PASSWORD)
#         MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{DB_NAME}?authSource={MONGO_AUTHDB}"

# else:
#     # Construct URI from individual credentials
#     _u = urllib.parse.quote_plus(DB_USERNAME)
#     _p = urllib.parse.quote_plus(DB_PASSWORD)
#     MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{DB_NAME}?authSource={MONGO_AUTHDB}"

# # Ensure AGENTS_DB_NAME matches DB_NAME (unless explicitly overridden)
# # This ensures both services use the same database for agents
# if not os.getenv("AGENTS_DB_NAME"):
#     AGENTS_DB_NAME = DB_NAME

# # MongoDB Configuration for Agent Configuration Storage
# # IMPORTANT: This MUST match the MONGO_URI database from acmevoice_generic_backend
# # Both services must use the same database name for agents collection
# # Collection name: "agents" (must match MONGO_COLLECTION_AGENTS in acmevoice_generic_backend)

# # Construct AGENTS_MONGO_URI using the same credentials but with agents database name
# # Use the same base URI but replace database name with AGENTS_DB_NAME
# if '@' in MONGO_URI and '/' in MONGO_URI.split('@')[1]:
#     # Extract credentials and host from MONGO_URI
#     uri_parts = MONGO_URI.split('@')
#     if len(uri_parts) == 2:
#         credentials = uri_parts[0]
#         host_and_rest = uri_parts[1]
#         # Split host:port and dbname?query
#         host_db_split = host_and_rest.split('/', 1)
#         if len(host_db_split) == 2:
#             host_port = host_db_split[0]
#             db_and_query = host_db_split[1]
#             # Extract query part
#             if '?' in db_and_query:
#                 query_part = '?' + db_and_query.split('?', 1)[1]
#             else:
#                 query_part = f"?authSource={MONGO_AUTHDB}"
#             # Construct URI with AGENTS_DB_NAME
#             AGENTS_MONGO_URI = f"{credentials}@{host_port}/{AGENTS_DB_NAME}{query_part}"
#         else:
#             # Fallback: construct from credentials
#             _u = urllib.parse.quote_plus(DB_USERNAME)
#             _p = urllib.parse.quote_plus(DB_PASSWORD)
#             AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"
#     else:
#         # Fallback: construct from credentials
#         _u = urllib.parse.quote_plus(DB_USERNAME)
#         _p = urllib.parse.quote_plus(DB_PASSWORD)
#         AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"
# else:
#     # Fallback: construct from credentials
#     _u = urllib.parse.quote_plus(DB_USERNAME)
#     _p = urllib.parse.quote_plus(DB_PASSWORD)
#     AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"

# AGENTS_COLLECTION_NAME = "agents"  # Must match MONGO_COLLECTION_AGENTS in acmevoice_generic_backend

# logger.info(f"[CONFIG] MongoDB URI: {MONGO_URI.split('@')[0]}@*** (database: {DB_NAME})")
# logger.info(f"[CONFIG] Agents MongoDB URI: {AGENTS_MONGO_URI.split('@')[0]}@*** (database: {AGENTS_DB_NAME}, collection: {AGENTS_COLLECTION_NAME})")

# # acmevoice_generic_backend API URL for forwarding config updates
# ACMEVOICE_BACKEND_API_URL = os.getenv("ACMEVOICE_BACKEND_API_URL", "https://api.example.com/api")

# def load_config(agent_id: Optional[str] = None):  
#     """
#     Load agent configuration from MongoDB.
    
#     If agent_id is provided, loads from acmevoice_generic_backend agents collection.
#     Otherwise, falls back to legacy configuration collection for backward compatibility.
    
#     Args:
#         agent_id: Optional agent ID to load specific agent configuration
    
#     Returns:
#         dict: Agent configuration with all settings (mapped to expected format)
    
#     Raises:
#         RuntimeError: If configuration not found in MongoDB
#     """
#     try:
#         # If agent_id is provided, load from agents collection
#         if agent_id:
#             # Extract database name from URI (same logic as acmevoice_generic_backend)
#             # The URI format is: mongodb://user:pass@host:port/dbname?authSource=...
#             # acmevoice_generic_backend extracts: MONGO_URI.split('/')[-1].split('?')[0]
#             db_name = AGENTS_DB_NAME
#             if not db_name:
#                 # Extract from URI (must match acmevoice_generic_backend logic)
#                 uri_parts = AGENTS_MONGO_URI.split('/')
#                 if len(uri_parts) > 3:
#                     db_part = uri_parts[-1].split('?')[0]
#                     if db_part:
#                         db_name = db_part
#                 if not db_name:
#                     db_name = "acmevoice_db"  # Fallback default
            
#             logger.info(f"[CONFIG LOAD] Attempting to load agent configuration")
#             logger.info(f"[CONFIG LOAD] agentId: {agent_id}")
#             # Log URI without credentials for security
#             uri_for_log = AGENTS_MONGO_URI
#             if '@' in uri_for_log:
#                 # Mask credentials: mongodb://user:pass@host -> mongodb://***@host
#                 parts = uri_for_log.split('@')
#                 if len(parts) == 2:
#                     uri_for_log = f"mongodb://***@{parts[1]}"
#             logger.info(f"[CONFIG LOAD] MongoDB URI: {uri_for_log}")
#             logger.info(f"[CONFIG LOAD] Database: {db_name}")
#             logger.info(f"[CONFIG LOAD] Collection: {AGENTS_COLLECTION_NAME}")
#             logger.info(f"[CONFIG LOAD] Expected location: {db_name}.{AGENTS_COLLECTION_NAME} (must match acmevoice_generic_backend)")
            
#             with MongoClient(AGENTS_MONGO_URI, serverSelectionTimeoutMS=5000) as client:
#                 db = client[db_name]
#                 collection = db[AGENTS_COLLECTION_NAME]
                
#                 # Verify collection exists and list all agents for debugging
#                 try:
#                     # Count total agents
#                     total_count = collection.count_documents({})
#                     logger.info(f"[CONFIG LOAD] Total agents in collection: {total_count}")
                    
#                     # List all agents for debugging
#                     all_agents = list(collection.find({}, {"agentId": 1, "name": 1}).limit(10))
#                     if all_agents:
#                         logger.info(f"[CONFIG LOAD] Sample agents found:")
#                         for agent in all_agents[:5]:
#                             agent_id_sample = agent.get('agentId')
#                             agent_name = agent.get('name', 'N/A')
#                             agent_id_type = type(agent_id_sample).__name__
#                             logger.info(f"[CONFIG LOAD]   - agentId: {agent_id_sample} (type: {agent_id_type}), name: {agent_name}")
#                     else:
#                         logger.warning(f"[CONFIG LOAD] No agents found in collection {db_name}.{AGENTS_COLLECTION_NAME}")
#                         logger.warning(f"[CONFIG LOAD] This means either:")
#                         logger.warning(f"[CONFIG LOAD]   1. Database/collection name mismatch with acmevoice_generic_backend")
#                         logger.warning(f"[CONFIG LOAD]   2. Agents collection is empty")
#                         logger.warning(f"[CONFIG LOAD]   3. Wrong database connection")
#                 except Exception as e:
#                     logger.error(f"[CONFIG LOAD] Error accessing collection: {e}")
                
#                 # Retrieve agent configuration by agentId
#                 # Try multiple formats to handle string/numeric differences
#                 agent_doc = None
#                 search_attempts = [
#                     ("string", agent_id),
#                     ("string (explicit)", str(agent_id)),
#                 ]
                
#                 # If agent_id is numeric, also try as integer
#                 if agent_id.isdigit():
#                     search_attempts.append(("integer", int(agent_id)))
                
#                 for attempt_type, search_value in search_attempts:
#                     agent_doc = collection.find_one({"agentId": search_value})
#                     if agent_doc:
#                         logger.info(f"[CONFIG LOAD] Found agent using {attempt_type} search: {search_value}")
#                         break
#                     else:
#                         logger.debug(f"[CONFIG LOAD] Not found with {attempt_type} search: {search_value}")
                
#                 if agent_doc:
#                     # Map acmevoice_generic_backend fields to generic_acmevoice expected format
#                     config_doc = {
#                         "voice": agent_doc.get("voice", "en-IN-Chirp3-HD-Sulafat"),
#                         "language": agent_doc.get("language", "en-IN"),
#                         "speed": agent_doc.get("speed", 1.0),
#                         "temperature": agent_doc.get("temperature", 0.0),
#                         "greeting": agent_doc.get("greeting", ""),
#                         "prompt": agent_doc.get("basePrompt", ""),  # Map basePrompt -> prompt
#                         "guardrails": agent_doc.get("guardrails", ""),
#                         "companyName": agent_doc.get("companyName", ""),
#                         "companyProfile": agent_doc.get("companyProfile", "")
#                     }
                    
#                     logger.info(f"✅ Configuration loaded from agents collection for agentId: {agent_id}")
#                     logger.info(f"✅ Loaded fields: {list(config_doc.keys())}")
                    
#                     # Log prompt preview to verify it's using the correct configuration
#                     prompt_preview = config_doc.get("prompt", "")[:200] if config_doc.get("prompt") else "NO PROMPT FOUND"
#                     logger.info(f"✅ Prompt preview (first 200 chars): {prompt_preview}...")
                    
#                     if config_doc.get("guardrails"):
#                         logger.info(f"✅ Guardrails loaded: {len(config_doc.get('guardrails', ''))} characters")
                    
#                     return config_doc
#                 else:
#                     # Agent not found - Provide detailed error message
#                     error_msg = f"Agent configuration not found for agentId: {agent_id} in database {db_name}, collection {AGENTS_COLLECTION_NAME}"
#                     logger.error("=" * 80)
#                     logger.error("❌ AGENT CONFIGURATION ERROR")
#                     logger.error("=" * 80)
#                     logger.error(f"Agent ID: {agent_id}")
#                     logger.error(f"Database: {db_name}")
#                     logger.error(f"Collection: {AGENTS_COLLECTION_NAME}")
#                     logger.error(f"Total agents in collection: {total_count}")
#                     logger.error("")
#                     logger.error("Possible causes:")
#                     logger.error("  1. Agent was never created via POST /api/agents")
#                     logger.error("  2. Agent was deleted")
#                     logger.error("  3. Database/collection mismatch between acmevoice_generic_backend and generic_acmevoice")
#                     logger.error("  4. Wrong agentId being used")
#                     logger.error("")
#                     logger.error("Solutions:")
#                     logger.error("  1. Create the agent via acmevoice_generic_backend API: POST /api/agents")
#                     logger.error("  2. Verify the agentId matches the one returned from GET /api/agents")
#                     logger.error("  3. Check that acmevoice_generic_backend MONGO_URI matches generic_acmevoice AGENTS_MONGO_URI")
#                     logger.error("  4. Verify both services are using the same database name")
#                     logger.error("=" * 80)
#                     raise RuntimeError(error_msg)
        
#         # Legacy configuration fallback - COMMENTED OUT
#         # This was loading from realestate_db with hardcoded "Jadara Real Estate" prompts
#         # DO NOT USE - All agents must be created through acmevoice_generic_backend API
#         # logger.info(f"Loading legacy configuration from MongoDB: {CONFIG_DB_NAME}.{CONFIG_COLLECTION_NAME}")
#         # with MongoClient(CONFIG_MONGO_URI, serverSelectionTimeoutMS=5000) as client:
#         #     db = client[CONFIG_DB_NAME]
#         #     collection = db[CONFIG_COLLECTION_NAME]
#         #     
#         #     # Retrieve configuration document
#         #     config_doc = collection.find_one({"_id": CONFIG_DOC_ID})
#         #     
#         #     if config_doc:
#         #         # Remove MongoDB _id field
#         #         config_doc.pop("_id", None)
#         #         config_doc.pop("updated_at", None)  # Remove timestamp metadata
#         #         
#         #         logger.info(f"Configuration loaded from MongoDB (collection: {CONFIG_COLLECTION_NAME})")
#         #         logger.info(f"Loaded fields: {list(config_doc.keys())}")
#         #         if "guardrails" in config_doc:
#         #             logger.info(f"Guardrails loaded: {len(config_doc.get('guardrails', ''))} characters")
#         #         
#         #         return config_doc
#         #     else:
#         #         logger.error(f"No configuration found in MongoDB. Please initialize configuration.")
#         #         raise RuntimeError("Configuration not found in MongoDB")
        
#         # If agent_id is None, we should require it
#         if agent_id is None:
#             raise RuntimeError("agent_id is required. Please provide agentId when loading configuration.")
                
#     except Exception as e:
#         logger.error(f"Error loading config from MongoDB: {e}")
#         raise

# def save_config(config):  
#     """
#     DEPRECATED: This function is no longer used.
#     All configuration updates should go through acmevoice_generic_backend API.
    
#     This function is kept for backward compatibility but should not be called.
#     Use acmevoice_generic_backend API endpoints instead.
#     """
#     logger.warning("save_config() is deprecated. All config updates should go through acmevoice_generic_backend API.")
#     raise RuntimeError("Direct config saves are disabled. Please use acmevoice_generic_backend API to update agent configurations.")
    
# def _build_transcript_from_history(session) -> List[Dict[str, Any]]:  # Extract user/assistant conversation turns
#     try:
#         hist = session.history.to_dict()
#         items = hist.get("items", [])
#     except Exception:
#         items = []
#     transcript = []
#     turn = 1
#     for it in items:
#         role = it.get("role")
#         content = it.get("content")
#         if role in ("user", "assistant") and content:
#             transcript.append({
#                 "id": it.get("id"),
#                 "role": role,
#                 "text": content,
#                 "turn": turn,
#             })
#             turn += 1
#     return transcript

# @fastapi_app.get("/config")
# async def get_config(request: Request):  
#     """
#     GET endpoint to retrieve agent configuration from MongoDB.
    
#     Query Parameters:
#         agentId (required): Agent ID to load specific agent configuration.
#                            Must be a valid agent ID from acmevoice_generic_backend agents collection.
    
#     Returns:
#         JSONResponse: Agent configuration from MongoDB
    
#     Raises:
#         400: If agentId is not provided
#         500: If agent configuration is not found
#     """
#     try:
#         # Get agentId from query parameter (required)
#         agent_id = request.query_params.get("agentId")
        
#         if not agent_id:
#             return JSONResponse(
#                 content={"error": "agentId query parameter is required"},
#                 status_code=400
#             )
        
#         config = load_config(agent_id=agent_id)
#         logger.info(f"Configuration retrieved for agentId: {agent_id}")
        
#         return JSONResponse(content=config)
#     except Exception as e:
#         logger.error(f"Error getting config from MongoDB: {e}")
#         return JSONResponse(content={"error": str(e)}, status_code=500)

# @fastapi_app.post("/config")
# async def update_config(request: Request):  
#     """
#     POST endpoint to update agent configuration.
    
#     This endpoint forwards the request to acmevoice_generic_backend API.
#     All configuration updates must go through acmevoice_generic_backend (single source of truth).
    
#     Query Parameters:
#         agentId (required): Agent ID to update configuration for
    
#     Request Body Example:
#     {
#         "voice": "ar-XA-Chirp3-HD-Achernar",
#         "language": "ar-XA",
#         "speed": 1.0,
#         "temperature": 0.5,
#         "greeting": "Hello...",
#         "basePrompt": "You are...",  # Note: use basePrompt (not prompt)
#         "guardrails": "Always...",
#         "companyName": "Company Name",
#         "companyProfile": "Company Profile"
#     }
    
#     Returns:
#         JSONResponse: Updated configuration from acmevoice_generic_backend
#     """
#     try:
#         # Get agentId from query parameter (required)
#         agent_id = request.query_params.get("agentId")
#         if not agent_id:
#             return JSONResponse(
#                 content={"error": "agentId query parameter is required"},
#                 status_code=400
#             )
        
#         config_update = await request.json()
        
#         # Map generic_acmevoice field names to acmevoice_generic_backend format
#         # If prompt is provided, map it to basePrompt
#         backend_update = {}
#         field_mapping = {
#             "voice": "voice",
#             "language": "language",
#             "speed": "speed",
#             "temperature": "temperature",
#             "greeting": "greeting",
#             "prompt": "basePrompt",  # Map prompt -> basePrompt
#             "basePrompt": "basePrompt",  # Also accept basePrompt directly
#             "guardrails": "guardrails",
#             "companyName": "companyName",
#             "companyProfile": "companyProfile"
#         }
        
#         for key, value in config_update.items():
#             backend_key = field_mapping.get(key)
#             if backend_key:
#                 backend_update[backend_key] = value
#             else:
#                 logger.warning(f"Ignoring unknown config field: {key}")
        
#         # Forward request to acmevoice_generic_backend API
#         backend_url = f"{ACMEVOICE_BACKEND_API_URL}/agents/{agent_id}"
        
#         async with aiohttp.ClientSession() as session:
#             async with session.put(
#                 backend_url,
#                 json=backend_update,
#                 headers={"Content-Type": "application/json"},
#                 timeout=aiohttp.ClientTimeout(total=10)
#             ) as response:
#                 if response.status == 200:
#                     updated_config = await response.json()
#                     logger.info(f"Configuration updated via acmevoice_generic_backend for agentId: {agent_id}")
                    
#                     # Map response back to generic_acmevoice format for consistency
#                     mapped_response = {
#                         "status": "updated",
#                         "message": "Configuration saved successfully via acmevoice_generic_backend",
#                         "agentId": agent_id,
#                         "updated_fields": list(backend_update.keys()),
#                         "config": {
#                             "voice": updated_config.get("voice"),
#                             "language": updated_config.get("language"),
#                             "speed": updated_config.get("speed"),
#                             "temperature": updated_config.get("temperature"),
#                             "greeting": updated_config.get("greeting"),
#                             "prompt": updated_config.get("basePrompt"),  # Map basePrompt -> prompt
#                             "guardrails": updated_config.get("guardrails"),
#                             "companyName": updated_config.get("companyName"),
#                             "companyProfile": updated_config.get("companyProfile")
#                         }
#                     }
                    
#                     return JSONResponse(content=mapped_response)
#                 else:
#                     error_text = await response.text()
#                     logger.error(f"Error updating config in acmevoice_generic_backend: {response.status} - {error_text}")
#                     return JSONResponse(
#                         content={"error": f"Failed to update config: {error_text}"},
#                         status_code=response.status
#                     )
    
#     except aiohttp.ClientError as e:
#         logger.error(f"Network error connecting to acmevoice_generic_backend: {e}")
#         return JSONResponse(
#             content={"error": f"Failed to connect to acmevoice_generic_backend: {str(e)}"},
#             status_code=503
#         )
#     except Exception as e:
#         logger.error(f"Error updating config: {e}")
#         return JSONResponse(content={"error": str(e)}, status_code=500)

# @fastapi_app.get("/getToken")
# async def get_token(  # Generate LiveKit access token for client connections
#     identity: Optional[str] = None,
#     name: Optional[str] = None,
#     room: Optional[str] = None,
#     agentId: Optional[str] = None  # Agent ID to use for configuration
# ):
#     try:
#         if identity is None:  # Generate unique identity if not provided
#             identity = f"user-{uuid.uuid4()}"
        
#         if name is None:
#             name = "User"
        
#         if room is None:  # Generate unique room name if not provided
#             room_name = f"room-{uuid.uuid4().hex[:8]}"
#         else:
#             room_name = room

#         # If agentId is provided, encode it in the room name
#         # Format: room-{agentId}-{random} or just room-{random} if no agentId
#         if agentId:
#             room_name = f"room-{agentId}-{uuid.uuid4().hex[:8]}"
#             logger.info(f"Token generated with agentId: {agentId} for room: {room_name}")

#         token = api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET) \
#             .with_identity(identity) \
#             .with_name(name) \
#             .with_grants(api.VideoGrants(
#                 room_join=True,
#                 room=room_name,
#                 can_publish=True,
#                 can_subscribe=True,
#                 can_publish_data=True
#             ))
        
#         jwt = token.to_jwt()

#         logger.info(f"Token generated for identity={identity}, room={room_name}")
        
#         return JSONResponse(content={
#             "room": room_name,
#             "token": jwt
#         })
    
#     except Exception as e:
#         logger.error(f"Error generating token: {e}")
#         return JSONResponse(content={"error": str(e)}, status_code=500)

# class Language(Enum):  # Supported languages
#     ENGLISH = "english"
#     ARABIC = "arabic"
#     JAPANESE = "japanese"

# @dataclass
# class Note:  # Conversation notes/annotations
#     id: str
#     content: str
#     timestamp: str

# @dataclass
# class UserData:  # Session state and user context
#     ctx: JobContext
#     notes: List[Note] = field(default_factory=list)
#     user_name: Optional[str] = None  # Set to anonymous per-session ID
#     language_preference: Language = Language.ENGLISH
#     language_switch_lock: bool = False
#     participant: Dict[str, Any] = field(default_factory=dict)  # Anonymized participant snapshot
#     participant_id: Optional[str] = None  # Unique per-session ID
#     started_at_dt: Optional[datetime] = None  # For duration computation

# QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "documents")

# _qdrant_client = QdrantClient(  # Vector database client for knowledge base
#     url=os.getenv("QDRANT_URL"),
# )

# openai_client.api_key = os.getenv("OPENAI_API_KEY")  # For GPT-4o-mini classifier only

# def _get_query_embedding(text: str) -> List[float]:  # Generate 768D embedding using Gemini (MUST match acmevoice_generic_backend)
#     """
#     Generate 768-dimensional embedding using Gemini text-embedding-004 model.
    
#     CRITICAL: This must match the embedding model used in acmevoice_generic_backend!
#     - Backend uses: Gemini text-embedding-004 (768 dimensions)
#     - Task type: retrieval_query (optimized for search queries)
    
#     Args:
#         text: Input text to embed (user query)
        
#     Returns:
#         List[float]: 768-dimensional embedding vector
#     """
#     try:
#         if not GEMINI_API_KEY:
#             raise RuntimeError("GEMINI_API_KEY not set - cannot generate embeddings")
        
#         # Generate embedding using Gemini (same model as backend)
#         # task_type="retrieval_query" optimizes embeddings for search queries
#         result = genai.embed_content(
#             model="models/text-embedding-004",
#             content=text,
#             task_type="retrieval_query"  # Use retrieval_query for queries (backend uses retrieval_document for documents)
#         )
        
#         # Extract the embedding array from response
#         # Returns 768-dimensional float array
#         embedding = result['embedding']
        
#         logger.debug(f"[Embedding] Generated 768D embedding for query: {text[:50]}...")
#         return embedding
        
#     except Exception as e:
#         logger.error(f"[Embedding] Error generating Gemini embedding: {e}")
#         raise RuntimeError(f"Failed to generate embedding: {e}")

# def _create_kb_search_tool(agent_id: Optional[str] = None):
#     """Create the knowledge base search tool function with agent_id bound."""
    
#     @function_tool()
#     async def search_knowledge_base(query: str) -> str:
#         """
#         Search the knowledge base for relevant information to answer the user's query.
        
#         Use this tool whenever you need to find specific information from stored documents,
#         data, or knowledge that might help provide accurate answers to the user's questions.
#         This tool uses semantic search to find the most relevant information based on the query.
        
#         Use this tool for:
#         - Questions about specific information, facts, or details
#         - Requests for information that might be in stored documents
#         - Any query where factual, domain-specific, or stored knowledge would be helpful
#         - When the user asks about something that might be documented in the knowledge base
        
#         Do not use this tool for:
#         - General greetings or casual conversation
#         - Simple acknowledgments or confirmations
#         - Questions that can be answered with general knowledge
        
#         Args:
#             query: The search query or question to search for in the knowledge base
        
#         Returns:
#             str: Relevant information from the knowledge base, or a message if no results found
#         """
#         return await _search_knowledge_base(query, agent_id=agent_id)
    
#     return search_knowledge_base

# async def _search_knowledge_base(query: str, agent_id: Optional[str] = None) -> str:
#     """
#     Internal function to search Qdrant knowledge base using semantic search.
    
#     Args:
#         query: Search query text (user's question/request)
#         agent_id: Optional agent ID to filter results (required for proper data isolation)
    
#     Returns:
#         str: Relevant information from knowledge base or error message
#     """
#     try:
#         logger.info(f"[Qdrant KB] Searching knowledge base for query: {query}, agentId: {agent_id}")
        
#         # Build filter conditions
#         filter_conditions = []
#         if agent_id:
#             # Add agentId filter for proper data isolation
#             filter_conditions.append(
#                 FieldCondition(key="agentId", match=MatchValue(value=agent_id))
#             )
#         else:
#             logger.warning("[Qdrant KB] ⚠️ No agentId provided - searching all documents (not recommended)")
        
#         # Generate 768D Gemini embedding for semantic search
#         query_vec = await asyncio.to_thread(_get_query_embedding, query)

#         # Build search parameters
#         search_kwargs = {
#             "collection_name": QDRANT_COLLECTION,
#             "query_vector": query_vec,
#             "limit": 3,
#             "search_params": SearchParams(
#                 hnsw_ef=128,
#                 exact=False
#             ),
#         }
        
#         # Add filter if agentId is provided
#         if agent_id and filter_conditions:
#             search_kwargs["query_filter"] = Filter(must=filter_conditions)
#             logger.info(f"[Qdrant KB] Filtering by agentId: {agent_id}")

#         results = await asyncio.to_thread(  # Semantic search using HNSW
#             _qdrant_client.search,
#             **search_kwargs
#         )

#         if not results:
#             logger.info(f"[Qdrant KB] No relevant results found (agentId: {agent_id or 'all'})")
#             return "No relevant information found in the knowledge base."

#         snippets = []  # Extract text from results
#         for r in results:
#             payload = r.payload or {}
#             title = payload.get("title", "").strip()
#             description = payload.get("description", "").strip()
            
#             # Combine title and description
#             if title and description:
#                 txt = f"{title}\n\n{description}"
#             elif title:
#                 txt = title
#             elif description:
#                 txt = description
#             else:
#                 continue  # Skip if no content
            
#             snippets.append(txt.strip())
        
#         if not snippets:
#             return "No relevant information found in the knowledge base."

#         combined = "\n---\n".join(snippets)
#         logger.info(f"[Qdrant KB] Found {len(snippets)} semantic matches (agentId: {agent_id or 'all'})")
        
#         return f"{combined[:1200]}"  # Truncate to 1200 chars
    
#     except Exception as e:
#         logger.error(f"[Qdrant KB] Error retrieving information: {e}")
#         return f"Error retrieving information: {e}"


# async def should_use_knowledge_base(query: str) -> bool:
#     """
#     Classify if a query needs knowledge base search using GPT-4o-mini.
    
#     This acts as a fast-path pre-filter to skip KB search for obvious non-KB queries
#     (greetings, acknowledgments, very short responses) to save costs and latency.
    
#     Args:
#         query: User's query text
        
#     Returns:
#         bool: True if KB search might be needed, False for obvious non-KB queries
#     """
#     try:
#         logger.info(f"[KB Classifier] 🔍 Analyzing query: '{query}'")
        
#         response = await asyncio.to_thread(  # Call OpenAI for YES/NO classification
#             openai_client.chat.completions.create,
#             model="gpt-4o-mini",
#             messages=[
#                 {
#                     "role": "system",
#                     "content": """You are a query classifier for an AI assistant with access to a knowledge base.

# Your job: Determine if the user's query requires searching the knowledge base for stored information.

# **Search KB (Reply "YES") when query:**
# - Asks about specific information, facts, or details
# - Requests information that might be in stored documents
# - Needs factual, domain-specific, or stored knowledge
# - Asks about something that might be documented
# - Requires specific data, policies, procedures, or information
# - Needs details about products, services, or entities
# - Asks "what", "how", "where", "when", "who" questions about specific topics

# **Don't search KB (Reply "NO") when query:**
# - Is a greeting (Hello, Hi, Good morning, Hey)
# - Is a thanks/acknowledgment (Thank you, Thanks, Okay, Sure)
# - Is a clarification request (Can you repeat? What did you say?)
# - Is casual chat (How are you? Nice talking to you)
# - Is a language switching request
# - Is a very short response (Yes, No, Hmm, OK)
# - Is a simple confirmation or agreement
# - Can be answered with general knowledge or conversation

# **IMPORTANT:** 
# - Reply ONLY with "YES" or "NO" (nothing else)
# - Works for all languages (English, Arabic, Japanese, etc.)
# - When uncertain, prefer "YES" (better to search than miss info)
# - Focus on whether the query needs specific stored information vs general conversation

# Examples:
# "What are your services?" → YES
# "Tell me about your products" → YES
# "What is the price?" → YES
# "What are your policies?" → YES
# "Hello, how are you?" → NO
# "Thank you so much" → NO
# "Can you repeat that?" → NO
# "Yes, that's correct" → NO
# "Okay" → NO"""
#                 },
#                 {
#                     "role": "user",
#                     "content": query
#                 }
#             ],
#             temperature=0.1,
#             max_tokens=5,
#             timeout=5.0
#         )
        
#         answer = response.choices[0].message.content.strip().upper()
#         needs_kb = (answer == "YES")
        
#         if needs_kb:
#             logger.info(f"[KB Classifier] ✅ MIGHT NEED KB - LLM will decide via function tool")
#         else:
#             logger.info(f"[KB Classifier] ❌ OBVIOUS NON-KB - Skipping KB search (greeting/acknowledgment)")
        
#         return needs_kb
        
#     except asyncio.TimeoutError:
#         logger.warning(f"[KB Classifier] ⏱️ TIMEOUT - Defaulting to let LLM decide")
#         return True  # Let LLM decide via function tool
        
#     except Exception as e:
#         logger.warning(f"[KB Classifier] ⚠️ ERROR: {e} - Defaulting to let LLM decide")
#         return True  # Let LLM decide via function tool


# class AcmevoiceAgent(Agent):  # AI agent with hybrid KB (Realtime API + GPT-4o-mini classifier + Qdrant RAG)
    
#     def __init__(self, config=None, agent_id: Optional[str] = None) -> None:  # Initialize with config (loads from MongoDB if None)
#         if config is None:
#             config = load_config(agent_id=agent_id)
        
#         instructions = config.get("prompt")
#         guardrails = config.get('guardrails')
        
#         # Get TTS configuration
#         configured_voice = config.get("voice")
#         configured_language = config.get("language")
#         configured_speed = config.get("speed", 1.0)
        
#         # Log the prompt being used for debugging
#         if instructions:
#             prompt_preview = instructions[:200] if len(instructions) > 200 else instructions
#             logger.info(f"[AcmevoiceAgent.__init__] Using prompt (preview): {prompt_preview}...")
#         else:
#             logger.warning("[AcmevoiceAgent.__init__] ⚠️ WARNING: No prompt found in config!")
        
#         # Log TTS configuration
#         logger.info(f"[AcmevoiceAgent.__init__] TTS Configuration:")
#         logger.info(f"  - Voice: {configured_voice}")
#         logger.info(f"  - Language: {configured_language}")
#         logger.info(f"  - Speed: {configured_speed}")
        
#         if guardrails:
#             instructions += f"\n\nGuardrails:\n{guardrails}"
        
#         # Add note about KB tool availability (tool will be available via function calling)
#         instructions += "\n\nYou have access to a knowledge base search tool (search_knowledge_base). Use this tool whenever you need to find specific information, facts, or details from stored documents or knowledge that would help answer the user's question. The tool searches through available documents using semantic search to find the most relevant information. Use it proactively when users ask questions that might be answered by information in the knowledge base."
        
#         logger.info("Initializing AcmevoiceAgent with HYBRID KB (Realtime API + Tool-based KB Search)")
        
#         # Create KB search tool with agent_id bound
#         kb_tool = _create_kb_search_tool(agent_id)
        
#         # Store tool and agent_id for later use
#         self._kb_tool = kb_tool
#         self._agent_id = agent_id
        
#         super().__init__(  # Initialize with LLM, TTS, and VAD
#             instructions=instructions,
            
#             llm=openai.realtime.RealtimeModel(  # OpenAI Realtime for voice conversation
#                 modalities=["text", "audio"],
#                 temperature=config.get("temperature"),
#                 turn_detection={  # Server-side VAD for fast responses
#                     "type": "server_vad",
#                     "threshold": 0.5,
#                     "prefix_padding_ms": 300,
#                     "silence_duration_ms": 500,
#                 },
#             ),
            
#             tts=google.TTS(  # Google TTS for Arabic/English/Japanese
#                 voice_name=configured_voice or "en-IN-Chirp3-HD-Sulafat",  # Default fallback
#                 language=configured_language or "en-IN",  # Default fallback
#                 speaking_rate=configured_speed,
#             ),
            
#             vad=silero.VAD.load(  # Silero VAD for speech detection
#                 activation_threshold=1.2,
#                 min_silence_duration=1.1
#             ),
#             #  fnc_ctx=[kb_tool],  # Register KB search tool - LLM will call it when needed
#         )
        
#         logger.info("✅ Knowledge base search tool created - will be registered when session starts")

#     async def _set_language_directive(self, lang_pref: Language):  # Switch language (updates chat context + TTS)
#         try:
#             chat_ctx = self.chat_ctx.copy()
            
#             chat_ctx.items = [i for i in chat_ctx.items if not (i.role == "system" and "respond in" in i.content.lower())]  # Remove old language directives
            
#             if lang_pref == Language.ARABIC:  # Switch to Arabic
#                 chat_ctx.add_message(role="system", content="You should now respond in Arabic.")
#                 self.tts.voice_name = "ar-XA-Chirp3-HD-Achernar"
#                 self.tts.language = "ar-XA"
#                 logger.info("Language switched to Arabic")
            
#             elif lang_pref == Language.JAPANESE:  # Switch to Japanese
#                 chat_ctx.add_message(role="system", content="You should now respond in Japanese.")
#                 self.tts.voice_name = "ja-JP-Chirp3-HD-Achernar"
#                 self.tts.language = "ja-JP"
#                 logger.info("Language switched to Japanese")
            
#             else:  # Switch to English
#                 chat_ctx.add_message(role="system", content="You should now respond in English.")
#                 self.tts.voice_name = "en-IN-Chirp3-HD-Sulafat"
#                 self.tts.language = "en-IN"
#                 logger.info("Language switched to English")

#             await self.update_chat_ctx(chat_ctx)
            
#         except Exception as e:
#             logger.error(f"Error setting language directive: {e}")

#     # ========================================
#     # SESSION LIFECYCLE EVENTS
#     # ========================================
    
#     async def on_enter(self) -> None:
#         """
#         Called when agent session starts (agent joins the room).
        
#         This method:
#         1. Registers KB search tool with the session
#         2. Loads dynamic configuration (prompt, guardrails, greeting)
#         3. Adds system prompt to chat context
#         4. Sends customizable greeting to the user
#         5. Sets up initial conversation state
#         """
#         try:
#             logger.info("Agent session started - on_enter() called")
            
#             # Register KB search tool with the chat context
#             # For OpenAI Realtime API, tools are registered via the chat context
#             if hasattr(self, '_kb_tool') and self._kb_tool:
#                 try:
#                     # Try to register the tool via chat context
#                     # Livekit agents may register tools through the chat context
#                     chat_ctx = self.chat_ctx.copy()
                    
#                     # Check if chat context has a function registry
#                     if hasattr(chat_ctx, 'register_tool'):
#                         chat_ctx.register_tool(self._kb_tool)
#                         await self.update_chat_ctx(chat_ctx)
#                         logger.info("✅ KB search tool registered via chat context")
#                     elif hasattr(self, 'register_tool'):
#                         self.register_tool(self._kb_tool)
#                         logger.info("✅ KB search tool registered via agent")
#                     else:
#                         # For now, log that tool is available but may need manual registration
#                         logger.info("ℹ️ KB search tool is available - OpenAI Realtime may auto-detect function_tool decorated functions")
#                         logger.info("ℹ️ Tool will be called automatically when LLM decides it's needed")
#                 except Exception as e:
#                     logger.error(f"❌ Error registering KB tool: {e}")
#                     logger.info("ℹ️ Continuing without explicit tool registration - tool may still work via function_tool decorator")
            
#             # Create a copy of current chat context
#             chat_ctx = self.chat_ctx.copy()
            
#             # Load latest configuration from MongoDB
#             # Try to get agent_id from session userdata if available
#             agent_id = None
#             if hasattr(self.session, 'userdata') and self.session.userdata:
#                 agent_id = getattr(self.session.userdata, "agentId", None)
            
#             config = load_config(agent_id=agent_id)
#             dynamic_prompt = config.get("prompt")
#             guardrails = config.get("guardrails")
            
#             # Log the prompt being used in on_enter
#             if dynamic_prompt:
#                 prompt_preview = dynamic_prompt[:200] if len(dynamic_prompt) > 200 else dynamic_prompt
#                 logger.info(f"[on_enter] ✅ Using prompt from config (preview): {prompt_preview}...")
#             else:
#                 logger.error("[on_enter] ❌ ERROR: No prompt found in config!")
            
#             # CRITICAL: Update TTS voice and language from config
#             # This ensures the agent uses the correct voice/language from agent configuration
#             configured_voice = config.get("voice")
#             configured_language = config.get("language")
#             configured_speed = config.get("speed", 1.0)
            
#             if configured_voice:
#                 self.tts.voice_name = configured_voice
#                 logger.info(f"[on_enter] ✅ TTS voice updated to: {configured_voice}")
#             else:
#                 logger.warning(f"[on_enter] ⚠️  No voice in config, using default: {self.tts.voice_name}")
            
#             if configured_language:
#                 self.tts.language = configured_language
#                 logger.info(f"[on_enter] ✅ TTS language updated to: {configured_language}")
#             else:
#                 logger.warning(f"[on_enter] ⚠️  No language in config, using default: {self.tts.language}")
            
#             if configured_speed:
#                 self.tts.speaking_rate = configured_speed
#                 logger.info(f"[on_enter] ✅ TTS speed updated to: {configured_speed}")
            
#             # Build complete system prompt with guardrails
#             full_prompt = dynamic_prompt
#             if guardrails:
#                 full_prompt += f"\n\nGuardrails:\n{guardrails}"
            
#             # Clear any existing system prompts to avoid conflicts
#             # Remove old system messages that might contain legacy prompts
#             chat_ctx.items = [i for i in chat_ctx.items if i.role != "system"]
            
#             # Add the new system prompt from configuration
#             chat_ctx.add_message(role="system", content=full_prompt)
#             await self.update_chat_ctx(chat_ctx)
#             logger.info("✅ System prompt from agent configuration added to chat context")

#             # Detect configured language and set initial language preference
#             # This fixes the issue where agent starts in wrong language
#             ud = self.session.userdata
            
#             # Set language preference based on configured language
#             # This determines which language the agent should use by default
#             if configured_language and configured_language.startswith("ar"):
#                 # Arabic configured
#                 ud.language_preference = Language.ARABIC
#                 # Don't add system message for Arabic - let the prompt handle it
#                 # The TTS is already set to Arabic above
#                 logger.info(f"[on_enter] ✅ Initial language preference set to ARABIC (from config: {configured_language})")
#                 logger.info(f"[on_enter] ✅ TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             elif configured_language and configured_language.startswith("ja"):
#                 # Japanese configured
#                 ud.language_preference = Language.JAPANESE
#                 logger.info(f"[on_enter] ✅ Initial language preference set to JAPANESE (from config: {configured_language})")
#                 logger.info(f"[on_enter] ✅ TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             elif configured_language and configured_language.startswith("en"):
#                 # English configured
#                 ud.language_preference = Language.ENGLISH
#                 logger.info(f"[on_enter] ✅ Initial language preference set to ENGLISH (from config: {configured_language})")
#                 logger.info(f"[on_enter] ✅ TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             else:
#                 # Unknown language, default to English
#                 ud.language_preference = Language.ENGLISH
#                 logger.warning(f"[on_enter] ⚠️  Unknown language in config: {configured_language}, defaulting to ENGLISH")
#                 logger.warning(f"[on_enter] ⚠️  TTS settings: voice={self.tts.voice_name}, language={self.tts.language}")

#             # Get customizable greeting from config
#             greet = config.get("greeting")
            
#             # Send greeting to user with interruption support
#             # allow_interruptions=True allows user to speak while greeting is playing
#             await self.session.say(greet, allow_interruptions=True)
#             logger.info(f"Greeting sent: {greet}")
            
#             # Add greeting to chat context for continuity
#             # This helps the agent remember what it just said
#             chat_ctx.add_message(role="assistant", content=greet)
#             await self.update_chat_ctx(chat_ctx)

#             # Log the anonymized participant ID for debugging / tracking
#             pid = getattr(self.session.userdata, "participant_id", None)
#             logger.info(f"[GREETING] participant_id={pid}, language_preference={ud.language_preference.value}")

            
#         except Exception as e:
#             # Log error with full traceback for debugging
#             logger.error(f"Error in on_enter: {e}", exc_info=True)

#     async def on_transcript(self, segment) -> None:  # Handle user transcript with KB retrieval + language switching
#         try:
#             ud = self.session.userdata
            
#             if ud.language_switch_lock:  # Skip if language switching in progress
#                 await super().on_transcript(segment)
#                 return
            
#             lang_code = (segment.language or "").lower()
#             transcript_text = segment.text.strip()
            
#             logger.info(f"[Transcript] 🎤 User said: '{transcript_text}' | Language: {lang_code}")

#             # Smart pre-filter: Use classifier for cost optimization and performance monitoring
#             # This provides insights into query patterns and helps optimize KB usage
#             # Note: The LLM still has full control via function tools - classifier is for analytics/optimization
#             word_count = len(transcript_text.split())
            
#             # Only use classifier for queries with 3+ words (shorter queries are usually obvious)
#             if word_count >= 3:
#                 needs_kb = await should_use_knowledge_base(transcript_text)
                
#                 if not needs_kb:
#                     # Fast-path: Obvious non-KB query (greeting, acknowledgment, etc.)
#                     # Classifier suggests this doesn't need KB, but LLM still has tool available
#                     # This helps with cost optimization and performance monitoring
#                     logger.info(f"[KB Pipeline] ⚡ FAST-PATH: Classifier suggests non-KB query (greeting/acknowledgment)")
#                     logger.info(f"[KB Pipeline] ℹ️ LLM still has KB tool available - will decide based on context")
#                 else:
#                     # Normal path: Query might need KB - let LLM decide via function tool
#                     logger.info(f"[KB Pipeline] 🔄 NORMAL-PATH: Query might need KB - LLM will decide via function tool")
#             else:
#                 # Very short queries (1-2 words) - usually greetings/acknowledgments
#                 # Skip classifier (saves API call) - let LLM handle directly
#                 logger.info(f"[KB Pipeline] ⚡ FAST-PATH: Short query ({word_count} words) - skipping classifier")

#             if lang_code.startswith("ar") and ud.language_preference != Language.ARABIC:  # Detect Arabic switch
#                 if any('\u0600' <= char <= '\u06FF' for char in transcript_text):  # Validate Arabic characters
#                     logger.info("[Language] 🌍 Switching to ARABIC")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.ARABIC
#                     await self._set_language_directive(Language.ARABIC)
#                     await self.session.say("حسنًا، الآن سنتحدث باللغة العربية.", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("ja") and ud.language_preference != Language.JAPANESE:  # Detect Japanese switch
#                 if any('\u3040' <= char <= '\u309F' or '\u30A0' <= char <= '\u30FF' or '\u4E00' <= char <= '\u9FAF' for char in transcript_text):  # Validate Japanese characters
#                     logger.info("[Language] 🌍 Switching to JAPANESE")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.JAPANESE
#                     await self._set_language_directive(Language.JAPANESE)
#                     await self.session.say("わかりました。日本語で続けます。", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("en") and ud.language_preference != Language.ENGLISH:  # Detect English switch
#                 logger.info("[Language] 🌍 Switching to ENGLISH")
                
#                 ud.language_switch_lock = True
#                 ud.language_preference = Language.ENGLISH
#                 await self._set_language_directive(Language.ENGLISH)
#                 await self.session.say("Sure, I'll continue in English.", allow_interruptions=True)
#                 await asyncio.sleep(1)
#                 ud.language_switch_lock = False

#             await super().on_transcript(segment)  # Pass to parent for agent processing
            
#         except Exception as e:
#             logger.error(f"[Transcript] ❌ ERROR in on_transcript: {e}", exc_info=True)
#             await super().on_transcript(segment)  # Continue even on error (graceful degradation)

# def _participant_snapshot(p) -> Dict[str, Any]:  # Create anonymized participant snapshot with fresh session ID
#     attrs = {}
#     try:
#         attrs = dict(getattr(p, "attributes", {}) or {})
#     except Exception:
#         attrs = {}
#     return {
#         "participant_id": str(uuid.uuid4()),
#         "identity": getattr(p, "identity", None),
#         "metadata": getattr(p, "metadata", None),
#         "attributes": attrs,
#         "joined_at": _now_iso_utc(),
#     }

# def save_session_to_mongo(session, room_name: str) -> Optional[str]:  # Persist anonymized session to MongoDB
#     try:
#         with MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000) as client:
#             db = client[MONGO_DB]
#             collection = db[MONGO_COLLECTION]

#             started_iso = (session.userdata.started_at_dt.isoformat(timespec="seconds").replace("+00:00", "Z")
#                            if session.userdata.started_at_dt else _now_iso_utc())
#             ended_iso = _now_iso_utc()

#             try:  # Calculate session duration
#                 duration_seconds = int(
#                     (datetime.fromisoformat(ended_iso.replace("Z","+00:00")) -
#                      datetime.fromisoformat(started_iso.replace("Z","+00:00"))).total_seconds()
#                 )
#             except Exception:
#                 duration_seconds = 0

#             participant = session.userdata.participant or {}
#             participant_id = session.userdata.participant_id or participant.get("participant_id") or str(uuid.uuid4())

#             doc = {  # Build session document
#                 "session_id": str(uuid.uuid4()),
#                 "room": {"name": room_name},
#                 "agent_identity": os.getenv("AGENT_IDENTITY"),

#                 "participant": {
#                     "participant_id": participant_id,
#                     "identity": participant.get("identity"),
#                     "metadata": participant.get("metadata"),
#                     "attributes": participant.get("attributes"),
#                     "joined_at": participant.get("joined_at"),
#                 },

#                 "language_preference": (
#                     session.userdata.language_preference.value
#                     if getattr(session.userdata, "language_preference", None) else None
#                 ),

#                 "transcript": _build_transcript_from_history(session),

#                 "started_at": started_iso,
#                 "ended_at": ended_iso,
#                 "duration": {"seconds": duration_seconds, "hms": _hms(duration_seconds)},
#             }

#             res = collection.insert_one(doc)
#             logger.info(f"[Mongo] ✅ Session data successfully saved to MongoDB!")
#             logger.info(f"[Mongo] Database: {MONGO_DB}, Collection: {MONGO_COLLECTION}")
#             logger.info(f"[Mongo] Document ID: {res.inserted_id}")
#             logger.info(f"[Mongo] Participant ID: {participant_id}, Room: {room_name}")
#             return str(res.inserted_id)
#     except Exception as e:
#         logger.error(f"[Mongo] Failed to save session: {e}")
#         return None


# async def entrypoint(ctx: JobContext):  # Main entrypoint: connect to room, start agent, manage lifecycle
#     try:
#         logger.info("Connecting to room...")
#         await ctx.connect()
#         logger.info("Connected to room successfully")

#         participant = await ctx.wait_for_participant()  # Wait for participant and assign anonymous ID
#         snap = _participant_snapshot(participant)
#         participant_id = snap["participant_id"]
#         logger.info(f"[PARTICIPANT:init] identity={snap.get('identity')} | assigned_id={participant_id}")

#         background_audio = BackgroundAudioPlayer(  # Setup ambient and thinking sounds
#             ambient_sound=AudioConfig(BuiltinAudioClip.OFFICE_AMBIENCE, volume=1.5),
#             thinking_sound=[
#                 AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=0.8),
#                 AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=0.7),
#             ],
#         )
        
#         session = AgentSession(  # Create session with preemptive generation for faster responses
#             userdata=UserData(ctx=ctx),
#             preemptive_generation=True,
#         )
#         session.userdata.participant = snap
#         session.userdata.participant_id = participant_id
#         session.userdata.user_name = participant_id  # Legacy field (anonymous ID)
#         session.userdata.started_at_dt = datetime.now(timezone.utc)

#         logger.info("Starting agent session...")
        
#         # Try to get agent_id from room name (format: room-{agentId}-{random})
#         # or from room metadata, or environment variable
#         agent_id = None
        
#         # First, try to extract from room name
#         # Format: room-{agentId}-{random8chars}
#         # Example: room-1733749200000-a1b2c3d4
#         if ctx.room and hasattr(ctx.room, 'name') and ctx.room.name:
#             room_name = ctx.room.name
#             logger.info(f"Attempting to extract agentId from room name: {room_name}")
#             # Check if room name matches the pattern: room-{agentId}-{random}
#             if room_name.startswith("room-"):
#                 # Remove "room-" prefix
#                 remaining = room_name[5:]  # "room-" is 5 characters
#                 # Split by last hyphen to separate agentId and random suffix
#                 # The random suffix is always 8 hex characters
#                 last_hyphen_idx = remaining.rfind("-")
#                 if last_hyphen_idx > 0:
#                     potential_agent_id = remaining[:last_hyphen_idx]
#                     random_suffix = remaining[last_hyphen_idx + 1:]
#                     # Validate: random suffix should be 8 hex characters
#                     # AgentId can be any string (typically numeric timestamp)
#                     if len(random_suffix) == 8 and all(c in '0123456789abcdef' for c in random_suffix.lower()):
#                         agent_id = potential_agent_id
#                         logger.info(f"Extracted agentId '{agent_id}' from room name: {room_name}")
        
#         # Second, try room metadata
#         if not agent_id and ctx.room and hasattr(ctx.room, 'metadata') and ctx.room.metadata:
#             try:
#                 import json
#                 metadata = json.loads(ctx.room.metadata) if isinstance(ctx.room.metadata, str) else ctx.room.metadata
#                 if isinstance(metadata, dict):
#                     agent_id = metadata.get("agentId")
#                 if agent_id:
#                     logger.info(f"Extracted agentId from room metadata: {agent_id}")
#             except Exception as e:
#                 logger.debug(f"Could not parse room metadata: {e}")
        
#         # Fallback to environment variable
#         if not agent_id:
#             agent_id = os.getenv("AGENT_ID")
#             if agent_id:
#                 logger.info(f"Using agentId from environment variable: {agent_id}")
        
#         # Store agent_id in session userdata for later use
#         if agent_id:
#             session.userdata.agentId = agent_id
#             logger.info(f"✅ Using agent configuration for agentId: {agent_id}")
#         else:
#             # Agent ID is required - all agents must be created through acmevoice_generic_backend
#             error_msg = "agentId is required but not found. Please ensure agentId is passed in the room name or metadata."
#             logger.error(error_msg)
#             raise RuntimeError(error_msg)
        
#         # Load configuration and log details
#         logger.info(f"[ENTRYPOINT] Loading configuration for agentId: {agent_id}")
#         current_config = load_config(agent_id=agent_id)
        
#         # Log loaded configuration details
#         logger.info(f"[ENTRYPOINT] Configuration loaded successfully:")
#         logger.info(f"  - Language: {current_config.get('language', 'N/A')}")
#         logger.info(f"  - Voice: {current_config.get('voice', 'N/A')}")
#         logger.info(f"  - Speed: {current_config.get('speed', 'N/A')}")
#         logger.info(f"  - Temperature: {current_config.get('temperature', 'N/A')}")
#         logger.info(f"  - Has prompt: {'Yes' if current_config.get('prompt') else 'No'}")
#         logger.info(f"  - Has greeting: {'Yes' if current_config.get('greeting') else 'No'}")

        
#         await session.start(
#             agent=AcmevoiceAgent(config=current_config, agent_id=agent_id),
#             room=ctx.room,
#             room_input_options=RoomInputOptions(
#                 noise_cancellation=noise_cancellation.BVCTelephony(),  # Telephony-optimized noise cancellation
#             ),
#         )
        
#         try:  # Start background audio (optional, non-blocking)
#             await background_audio.start(room=ctx.room, agent_session=session)
#             logger.info("Background audio started")
#         except Exception as e:
#             logger.warning(f"Failed to start background audio: {e}")
        
#         try:  # Keep session alive until room closes
#             while ctx.room is not None and not getattr(ctx.room, "is_closed", False):
#                 await asyncio.sleep(1)
#         finally:
#             try:  # Save session on exit
#                 logger.info("[Mongo] Attempting to save session data...")
#                 room_name = ctx.room.name if ctx.room else "unknown-room"
#                 await asyncio.to_thread(save_session_to_mongo, session, room_name)
#             except Exception as e:
#                 logger.error(f"[Mongo] ❌ Failed to save session: {e}", exc_info=True)
#             try:  # Cleanup audio + session
#                 await background_audio.aclose()
#                 logger.info("Background audio stopped")
#             except Exception as e:
#                 logger.warning(f"Error stopping background audio: {e}")
#             try:
#                 await session.aclose()
#             except Exception:
#                 pass
                
#     except Exception as e:
#         logger.error(f"Error in entrypoint: {e}", exc_info=True)
#         raise

# if __name__ == "__main__":
#     import threading
#     import uvicorn

#     def run_fastapi():  # Run FastAPI server in separate thread for token generation and config management
#         uvicorn.run(
#             fastapi_app,
#             host="0.0.0.0",
#             port=int(os.getenv("PORT", 9000)),
#             log_level="info"
#         )

#     threading.Thread(target=run_fastapi, daemon=True).start()  # Start FastAPI in daemon thread
#     logger.info("FastAPI server started on port 9000")
#     logger.info("Available endpoints: /getToken, /config (GET/POST)")

#     room_name = os.getenv("ROOM_NAME", "realestate-room")  # Configure from environment
#     agent_identity = os.getenv("AGENT_IDENTITY", f"real-estate-collect-{uuid.uuid4().hex[:8]}")

#     logger.info(f"Starting agent with room={room_name}, identity={agent_identity}")

#     cli.run_app(  # Launch LiveKit agent worker
#         WorkerOptions(
#             entrypoint_fnc=entrypoint,
#         )
#     )



# ===========================================================================================================







# import logging  
# import uuid  
# import asyncio 
# from enum import Enum
# from dataclasses import dataclass, field
# from typing import Optional, List, Dict, Any
# import os  
# from dotenv import load_dotenv 
# import json
# import aiohttp

# import urllib.parse
# from pymongo import MongoClient
# from datetime import datetime, timezone

# from livekit.agents import JobContext, WorkerOptions, cli, RoomInputOptions
# from livekit.agents import Agent, AgentSession
# from livekit.agents.llm import function_tool  
# from livekit.agents import BackgroundAudioPlayer, AudioConfig, BuiltinAudioClip  
# from livekit.plugins import google, silero  
# from livekit.plugins import openai, noise_cancellation  
# from livekit import api  

# from fastapi import FastAPI, Request, Response
# from fastapi.responses import JSONResponse
# from fastapi.middleware.cors import CORSMiddleware

# import openai as openai_client
# import google.generativeai as genai

# from qdrant_client import QdrantClient
# from qdrant_client.models import Filter, FieldCondition, MatchText, MatchValue, SearchParams

# def _now_iso_utc() -> str:  # Return current UTC time in ISO format
#     return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

# def _hms(total_seconds: int) -> str:  # Convert seconds to HH:MM:SS format
#     h, rem = divmod(total_seconds, 3600)
#     m, s = divmod(rem, 60)
#     return f"{h:02d}:{m:02d}:{s:02d}"

# fastapi_app = FastAPI()

# fastapi_app.add_middleware(  # Enable CORS for web client requests
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # All configuration including prompts and guardrails come from MongoDB only

# logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
# logger = logging.getLogger("acmevoice-agent1")
# logger.setLevel(logging.INFO)

# load_dotenv()  # Load environment variables from .env file
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key.json"  # Google TTS credentials

# LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
# LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

# # Gemini API Configuration for embeddings (must match acmevoice_generic_backend)
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# if GEMINI_API_KEY:
#     genai.configure(api_key=GEMINI_API_KEY)
#     logger.info("Gemini API configured for embeddings")
# else:
#     logger.warning("⚠️ GEMINI_API_KEY not set - KB embeddings will fail!")

# if not LIVEKIT_API_KEY or not LIVEKIT_API_SECRET:  # Validate LiveKit credentials
#     raise RuntimeError("LIVEKIT_API_KEY and LIVEKIT_API_SECRET must be set as environment variables.")

# # MongoDB Configuration - Use environment variables from .env
# # Supports both individual credentials and MONGODB_URI
# DB_USERNAME = os.getenv("DB_USERNAME", "admin")
# DB_PASSWORD = os.getenv("DB_PASSWORD", "AcmeaiPharma@123")
# DB_HOST = os.getenv("DB_HOST", "203.0.113.10")
# DB_PORT = os.getenv("DB_PORT", "27017")
# DB_NAME = os.getenv("DB_NAME", "acmevoice_db")  # Database name for sessions
# # AGENTS_DB_NAME defaults to DB_NAME to ensure both services use the same database
# AGENTS_DB_NAME = os.getenv("AGENTS_DB_NAME", os.getenv("DB_NAME", "acmevoice_db"))  # Database name for agents (must match acmevoice_generic_backend)
# MONGO_AUTHDB = os.getenv("MONGO_AUTHDB", "admin")
# MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "acmevoice_sessions")

# # Try to use MONGODB_URI from environment, otherwise construct from individual credentials
# MONGODB_URI = os.getenv("MONGODB_URI")
# if MONGODB_URI:
#     # Parse the URI to check if it has a database name
#     # Format: mongodb://user:pass@host:port/dbname?authSource=admin
#     # Or: mongodb://user:pass@host:port/?authSource=admin (no database)
    
#     # Check if URI has a database name (after the last / and before ?)
#     if '@' in MONGODB_URI:
#         # Split at @ to get credentials and host/db part
#         parts_after_at = MONGODB_URI.split('@', 1)[1]
#         if '/' in parts_after_at:
#             # Split host:port and dbname?query
#             host_and_rest = parts_after_at.split('/', 1)
#             if len(host_and_rest) == 2:
#                 host_port = host_and_rest[0]
#                 db_and_query = host_and_rest[1]
#                 # Check if db_and_query starts with ? (no database name)
#                 if db_and_query.startswith('?'):
#                     # No database name, add it
#                     query_part = db_and_query
#                     credentials_part = MONGODB_URI.split('@')[0]
#                     MONGO_URI = f"{credentials_part}@{host_port}/{DB_NAME}{query_part}"
#                 else:
#                     # Database name exists, extract it
#                     db_part = db_and_query.split('?')[0]
#                     if db_part:
#                         DB_NAME = db_part
#                     MONGO_URI = MONGODB_URI
#         else:
#             # No / after @, add database name
#             credentials_part = MONGODB_URI.split('@')[0]
#             MONGO_URI = f"{credentials_part}@{parts_after_at}/{DB_NAME}?authSource={MONGO_AUTHDB}"
#     else:
#         # Invalid URI format, construct from credentials
#         _u = urllib.parse.quote_plus(DB_USERNAME)
#         _p = urllib.parse.quote_plus(DB_PASSWORD)
#         MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{DB_NAME}?authSource={MONGO_AUTHDB}"

# else:
#     # Construct URI from individual credentials
#     _u = urllib.parse.quote_plus(DB_USERNAME)
#     _p = urllib.parse.quote_plus(DB_PASSWORD)
#     MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{DB_NAME}?authSource={MONGO_AUTHDB}"

# # Ensure AGENTS_DB_NAME matches DB_NAME (unless explicitly overridden)
# # This ensures both services use the same database for agents
# if not os.getenv("AGENTS_DB_NAME"):
#     AGENTS_DB_NAME = DB_NAME

# # MongoDB Configuration for Agent Configuration Storage
# # IMPORTANT: This MUST match the MONGO_URI database from acmevoice_generic_backend
# # Both services must use the same database name for agents collection
# # Collection name: "agents" (must match MONGO_COLLECTION_AGENTS in acmevoice_generic_backend)

# # Construct AGENTS_MONGO_URI using the same credentials but with agents database name
# # Use the same base URI but replace database name with AGENTS_DB_NAME
# if '@' in MONGO_URI and '/' in MONGO_URI.split('@')[1]:
#     # Extract credentials and host from MONGO_URI
#     uri_parts = MONGO_URI.split('@')
#     if len(uri_parts) == 2:
#         credentials = uri_parts[0]
#         host_and_rest = uri_parts[1]
#         # Split host:port and dbname?query
#         host_db_split = host_and_rest.split('/', 1)
#         if len(host_db_split) == 2:
#             host_port = host_db_split[0]
#             db_and_query = host_db_split[1]
#             # Extract query part
#             if '?' in db_and_query:
#                 query_part = '?' + db_and_query.split('?', 1)[1]
#             else:
#                 query_part = f"?authSource={MONGO_AUTHDB}"
#             # Construct URI with AGENTS_DB_NAME
#             AGENTS_MONGO_URI = f"{credentials}@{host_port}/{AGENTS_DB_NAME}{query_part}"
#         else:
#             # Fallback: construct from credentials
#             _u = urllib.parse.quote_plus(DB_USERNAME)
#             _p = urllib.parse.quote_plus(DB_PASSWORD)
#             AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"
#     else:
#         # Fallback: construct from credentials
#         _u = urllib.parse.quote_plus(DB_USERNAME)
#         _p = urllib.parse.quote_plus(DB_PASSWORD)
#         AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"
# else:
#     # Fallback: construct from credentials
#     _u = urllib.parse.quote_plus(DB_USERNAME)
#     _p = urllib.parse.quote_plus(DB_PASSWORD)
#     AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"

# AGENTS_COLLECTION_NAME = "agents"  # Must match MONGO_COLLECTION_AGENTS in acmevoice_generic_backend

# logger.info(f"[CONFIG] MongoDB URI: {MONGO_URI.split('@')[0]}@*** (database: {DB_NAME})")
# logger.info(f"[CONFIG] Agents MongoDB URI: {AGENTS_MONGO_URI.split('@')[0]}@*** (database: {AGENTS_DB_NAME}, collection: {AGENTS_COLLECTION_NAME})")

# # acmevoice_generic_backend API URL for forwarding config updates
# ACMEVOICE_BACKEND_API_URL = os.getenv("ACMEVOICE_BACKEND_API_URL", "https://api.example.com/api")

# def load_config(agent_id: Optional[str] = None):  
#     """
#     Load agent configuration from MongoDB.
    
#     If agent_id is provided, loads from acmevoice_generic_backend agents collection.
#     Otherwise, falls back to legacy configuration collection for backward compatibility.
    
#     Args:
#         agent_id: Optional agent ID to load specific agent configuration
    
#     Returns:
#         dict: Agent configuration with all settings (mapped to expected format)
    
#     Raises:
#         RuntimeError: If configuration not found in MongoDB
#     """
#     try:
#         # If agent_id is provided, load from agents collection
#         if agent_id:
#             # Extract database name from URI (same logic as acmevoice_generic_backend)
#             # The URI format is: mongodb://user:pass@host:port/dbname?authSource=...
#             # acmevoice_generic_backend extracts: MONGO_URI.split('/')[-1].split('?')[0]
#             db_name = AGENTS_DB_NAME
#             if not db_name:
#                 # Extract from URI (must match acmevoice_generic_backend logic)
#                 uri_parts = AGENTS_MONGO_URI.split('/')
#                 if len(uri_parts) > 3:
#                     db_part = uri_parts[-1].split('?')[0]
#                     if db_part:
#                         db_name = db_part
#                 if not db_name:
#                     db_name = "acmevoice_db"  # Fallback default
            
#             logger.info(f"[CONFIG LOAD] Attempting to load agent configuration")
#             logger.info(f"[CONFIG LOAD] agentId: {agent_id}")
#             # Log URI without credentials for security
#             uri_for_log = AGENTS_MONGO_URI
#             if '@' in uri_for_log:
#                 # Mask credentials: mongodb://user:pass@host -> mongodb://***@host
#                 parts = uri_for_log.split('@')
#                 if len(parts) == 2:
#                     uri_for_log = f"mongodb://***@{parts[1]}"
#             logger.info(f"[CONFIG LOAD] MongoDB URI: {uri_for_log}")
#             logger.info(f"[CONFIG LOAD] Database: {db_name}")
#             logger.info(f"[CONFIG LOAD] Collection: {AGENTS_COLLECTION_NAME}")
#             logger.info(f"[CONFIG LOAD] Expected location: {db_name}.{AGENTS_COLLECTION_NAME} (must match acmevoice_generic_backend)")
            
#             with MongoClient(AGENTS_MONGO_URI, serverSelectionTimeoutMS=5000) as client:
#                 db = client[db_name]
#                 collection = db[AGENTS_COLLECTION_NAME]
                
#                 # Verify collection exists and list all agents for debugging
#                 try:
#                     # Count total agents
#                     total_count = collection.count_documents({})
#                     logger.info(f"[CONFIG LOAD] Total agents in collection: {total_count}")
                    
#                     # List all agents for debugging
#                     all_agents = list(collection.find({}, {"agentId": 1, "name": 1}).limit(10))
#                     if all_agents:
#                         logger.info(f"[CONFIG LOAD] Sample agents found:")
#                         for agent in all_agents[:5]:
#                             agent_id_sample = agent.get('agentId')
#                             agent_name = agent.get('name', 'N/A')
#                             agent_id_type = type(agent_id_sample).__name__
#                             logger.info(f"[CONFIG LOAD]   - agentId: {agent_id_sample} (type: {agent_id_type}), name: {agent_name}")
#                     else:
#                         logger.warning(f"[CONFIG LOAD] No agents found in collection {db_name}.{AGENTS_COLLECTION_NAME}")
#                         logger.warning(f"[CONFIG LOAD] This means either:")
#                         logger.warning(f"[CONFIG LOAD]   1. Database/collection name mismatch with acmevoice_generic_backend")
#                         logger.warning(f"[CONFIG LOAD]   2. Agents collection is empty")
#                         logger.warning(f"[CONFIG LOAD]   3. Wrong database connection")
#                 except Exception as e:
#                     logger.error(f"[CONFIG LOAD] Error accessing collection: {e}")
                
#                 # Retrieve agent configuration by agentId
#                 # Try multiple formats to handle string/numeric differences
#                 agent_doc = None
#                 search_attempts = [
#                     ("string", agent_id),
#                     ("string (explicit)", str(agent_id)),
#                 ]
                
#                 # If agent_id is numeric, also try as integer
#                 if agent_id.isdigit():
#                     search_attempts.append(("integer", int(agent_id)))
                
#                 for attempt_type, search_value in search_attempts:
#                     agent_doc = collection.find_one({"agentId": search_value})
#                     if agent_doc:
#                         logger.info(f"[CONFIG LOAD] Found agent using {attempt_type} search: {search_value}")
#                         break
#                     else:
#                         logger.debug(f"[CONFIG LOAD] Not found with {attempt_type} search: {search_value}")
                
#                 if agent_doc:
#                     # Map acmevoice_generic_backend fields to generic_acmevoice expected format
#                     config_doc = {
#                         "voice": agent_doc.get("voice", "en-IN-Chirp3-HD-Sulafat"),
#                         "language": agent_doc.get("language", "en-IN"),
#                         "speed": agent_doc.get("speed", 1.0),
#                         "temperature": agent_doc.get("temperature", 0.0),
#                         "greeting": agent_doc.get("greeting", ""),
#                         "prompt": agent_doc.get("basePrompt", ""),  # Map basePrompt -> prompt
#                         "guardrails": agent_doc.get("guardrails", ""),
#                         "companyName": agent_doc.get("companyName", ""),
#                         "companyProfile": agent_doc.get("companyProfile", "")
#                     }
                    
#                     logger.info(f"✅ Configuration loaded from agents collection for agentId: {agent_id}")
#                     logger.info(f"✅ Loaded fields: {list(config_doc.keys())}")
                    
#                     # Log prompt preview to verify it's using the correct configuration
#                     prompt_preview = config_doc.get("prompt", "")[:200] if config_doc.get("prompt") else "NO PROMPT FOUND"
#                     logger.info(f"✅ Prompt preview (first 200 chars): {prompt_preview}...")
                    
#                     if config_doc.get("guardrails"):
#                         logger.info(f"✅ Guardrails loaded: {len(config_doc.get('guardrails', ''))} characters")
                    
#                     return config_doc
#                 else:
#                     # Agent not found - Provide detailed error message
#                     error_msg = f"Agent configuration not found for agentId: {agent_id} in database {db_name}, collection {AGENTS_COLLECTION_NAME}"
#                     logger.error("=" * 80)
#                     logger.error("❌ AGENT CONFIGURATION ERROR")
#                     logger.error("=" * 80)
#                     logger.error(f"Agent ID: {agent_id}")
#                     logger.error(f"Database: {db_name}")
#                     logger.error(f"Collection: {AGENTS_COLLECTION_NAME}")
#                     logger.error(f"Total agents in collection: {total_count}")
#                     logger.error("")
#                     logger.error("Possible causes:")
#                     logger.error("  1. Agent was never created via POST /api/agents")
#                     logger.error("  2. Agent was deleted")
#                     logger.error("  3. Database/collection mismatch between acmevoice_generic_backend and generic_acmevoice")
#                     logger.error("  4. Wrong agentId being used")
#                     logger.error("")
#                     logger.error("Solutions:")
#                     logger.error("  1. Create the agent via acmevoice_generic_backend API: POST /api/agents")
#                     logger.error("  2. Verify the agentId matches the one returned from GET /api/agents")
#                     logger.error("  3. Check that acmevoice_generic_backend MONGO_URI matches generic_acmevoice AGENTS_MONGO_URI")
#                     logger.error("  4. Verify both services are using the same database name")
#                     logger.error("=" * 80)
#                     raise RuntimeError(error_msg)
        
#         # Legacy configuration fallback - COMMENTED OUT
#         # This was loading from realestate_db with hardcoded "Jadara Real Estate" prompts
#         # DO NOT USE - All agents must be created through acmevoice_generic_backend API
#         # logger.info(f"Loading legacy configuration from MongoDB: {CONFIG_DB_NAME}.{CONFIG_COLLECTION_NAME}")
#         # with MongoClient(CONFIG_MONGO_URI, serverSelectionTimeoutMS=5000) as client:
#         #     db = client[CONFIG_DB_NAME]
#         #     collection = db[CONFIG_COLLECTION_NAME]
#         #     
#         #     # Retrieve configuration document
#         #     config_doc = collection.find_one({"_id": CONFIG_DOC_ID})
#         #     
#         #     if config_doc:
#         #         # Remove MongoDB _id field
#         #         config_doc.pop("_id", None)
#         #         config_doc.pop("updated_at", None)  # Remove timestamp metadata
#         #         
#         #         logger.info(f"Configuration loaded from MongoDB (collection: {CONFIG_COLLECTION_NAME})")
#         #         logger.info(f"Loaded fields: {list(config_doc.keys())}")
#         #         if "guardrails" in config_doc:
#         #             logger.info(f"Guardrails loaded: {len(config_doc.get('guardrails', ''))} characters")
#         #         
#         #         return config_doc
#         #     else:
#         #         logger.error(f"No configuration found in MongoDB. Please initialize configuration.")
#         #         raise RuntimeError("Configuration not found in MongoDB")
        
#         # If agent_id is None, we should require it
#         if agent_id is None:
#             raise RuntimeError("agent_id is required. Please provide agentId when loading configuration.")
                
#     except Exception as e:
#         logger.error(f"Error loading config from MongoDB: {e}")
#         raise

# def save_config(config):  
#     """
#     DEPRECATED: This function is no longer used.
#     All configuration updates should go through acmevoice_generic_backend API.
    
#     This function is kept for backward compatibility but should not be called.
#     Use acmevoice_generic_backend API endpoints instead.
#     """
#     logger.warning("save_config() is deprecated. All config updates should go through acmevoice_generic_backend API.")
#     raise RuntimeError("Direct config saves are disabled. Please use acmevoice_generic_backend API to update agent configurations.")

# def _build_system_prompt(
#     base_prompt: str,
#     company_name: str = "",
#     company_profile: str = "",
#     guardrails: str = ""
# ) -> str:
#     """
#     Build final system prompt by combining base prompt with company context.
    
#     This is a generic, domain-agnostic function that works for any agent type
#     (finance, real estate, customer support, sales, etc.).
    
#     All content is dynamic - comes from database/config parameters.
#     No hardcoded content - only generic assembly structure.
    
#     Args:
#         base_prompt: Base prompt instructions from database (domain-agnostic)
#         company_name: Company name from database (optional)
#         company_profile: Company profile from database (optional)
#         guardrails: Guardrails from database (optional)
    
#     Returns:
#         str: Final system prompt with company context (if provided)
#     """
#     prompt_parts = []
    
#     # Add company identity section if company name exists
#     if company_name and company_name.strip():
#         prompt_parts.append(f"You are an AI assistant representing {company_name.strip()}.")
        
#         # Add company profile context if it exists
#         if company_profile and company_profile.strip():
#             prompt_parts.append(f"About {company_name.strip()}: {company_profile.strip()}")
    
#     # Add base prompt as primary directive
#     if base_prompt and base_prompt.strip():
#         if prompt_parts:
#             # If we have company context, add base prompt as directive
#             prompt_parts.append(f"Your primary directive: {base_prompt.strip()}")
#         else:
#             # If no company context, use base prompt as-is
#             prompt_parts.append(base_prompt.strip())
    
#     # Add guardrails if they exist
#     if guardrails and guardrails.strip():
#         prompt_parts.append(f"\n\nGuardrails:\n{guardrails.strip()}")
    
#     # Join all parts with double newline separator
#     final_prompt = "\n\n".join(prompt_parts) if prompt_parts else base_prompt or ""
    
#     return final_prompt

# def _build_greeting(greeting: str, company_name: str = "") -> str:
#     """
#     Build greeting with company name if available.
    
#     This is a generic function that works for any agent type.
#     All content is dynamic - comes from database/config parameters.
    
#     Args:
#         greeting: Base greeting from database (optional)
#         company_name: Company name from database (optional)
    
#     Returns:
#         str: Enhanced greeting with company name (if provided)
#     """
#     if company_name and company_name.strip():
#         if greeting and greeting.strip():
#             # Both company name and custom greeting provided
#             return f"Hello! Welcome to {company_name.strip()}. {greeting.strip()}"
#         else:
#             # Only company name provided, use generic greeting
#             return f"Hello! Welcome to {company_name.strip()}. How can I assist you today?"
#     else:
#         # No company name, use custom greeting or default
#         return greeting if greeting and greeting.strip() else "Hello! How can I assist you today?"
    
# def _build_transcript_from_history(session) -> List[Dict[str, Any]]:  # Extract user/assistant conversation turns
#     try:
#         hist = session.history.to_dict()
#         items = hist.get("items", [])
#     except Exception:
#         items = []
#     transcript = []
#     turn = 1
#     for it in items:
#         role = it.get("role")
#         content = it.get("content")
#         if role in ("user", "assistant") and content:
#             transcript.append({
#                 "id": it.get("id"),
#                 "role": role,
#                 "text": content,
#                 "turn": turn,
#             })
#             turn += 1
#     return transcript

# @fastapi_app.get("/config")
# async def get_config(request: Request):  
#     """
#     GET endpoint to retrieve agent configuration from MongoDB.
    
#     Query Parameters:
#         agentId (required): Agent ID to load specific agent configuration.
#                            Must be a valid agent ID from acmevoice_generic_backend agents collection.
    
#     Returns:
#         JSONResponse: Agent configuration from MongoDB
    
#     Raises:
#         400: If agentId is not provided
#         500: If agent configuration is not found
#     """
#     try:
#         # Get agentId from query parameter (required)
#         agent_id = request.query_params.get("agentId")
        
#         if not agent_id:
#             return JSONResponse(
#                 content={"error": "agentId query parameter is required"},
#                 status_code=400
#             )
        
#         config = load_config(agent_id=agent_id)
#         logger.info(f"Configuration retrieved for agentId: {agent_id}")
        
#         return JSONResponse(content=config)
#     except Exception as e:
#         logger.error(f"Error getting config from MongoDB: {e}")
#         return JSONResponse(content={"error": str(e)}, status_code=500)

# @fastapi_app.post("/config")
# async def update_config(request: Request):  
#     """
#     POST endpoint to update agent configuration.
    
#     This endpoint forwards the request to acmevoice_generic_backend API.
#     All configuration updates must go through acmevoice_generic_backend (single source of truth).
    
#     Query Parameters:
#         agentId (required): Agent ID to update configuration for
    
#     Request Body Example:
#     {
#         "voice": "ar-XA-Chirp3-HD-Achernar",
#         "language": "ar-XA",
#         "speed": 1.0,
#         "temperature": 0.5,
#         "greeting": "Hello...",
#         "basePrompt": "You are...",  # Note: use basePrompt (not prompt)
#         "guardrails": "Always...",
#         "companyName": "Company Name",
#         "companyProfile": "Company Profile"
#     }
    
#     Returns:
#         JSONResponse: Updated configuration from acmevoice_generic_backend
#     """
#     try:
#         # Get agentId from query parameter (required)
#         agent_id = request.query_params.get("agentId")
#         if not agent_id:
#             return JSONResponse(
#                 content={"error": "agentId query parameter is required"},
#                 status_code=400
#             )
        
#         config_update = await request.json()
        
#         # Map generic_acmevoice field names to acmevoice_generic_backend format
#         # If prompt is provided, map it to basePrompt
#         backend_update = {}
#         field_mapping = {
#             "voice": "voice",
#             "language": "language",
#             "speed": "speed",
#             "temperature": "temperature",
#             "greeting": "greeting",
#             "prompt": "basePrompt",  # Map prompt -> basePrompt
#             "basePrompt": "basePrompt",  # Also accept basePrompt directly
#             "guardrails": "guardrails",
#             "companyName": "companyName",
#             "companyProfile": "companyProfile"
#         }
        
#         for key, value in config_update.items():
#             backend_key = field_mapping.get(key)
#             if backend_key:
#                 backend_update[backend_key] = value
#             else:
#                 logger.warning(f"Ignoring unknown config field: {key}")
        
#         # Forward request to acmevoice_generic_backend API
#         backend_url = f"{ACMEVOICE_BACKEND_API_URL}/agents/{agent_id}"
        
#         async with aiohttp.ClientSession() as session:
#             async with session.put(
#                 backend_url,
#                 json=backend_update,
#                 headers={"Content-Type": "application/json"},
#                 timeout=aiohttp.ClientTimeout(total=10)
#             ) as response:
#                 if response.status == 200:
#                     updated_config = await response.json()
#                     logger.info(f"Configuration updated via acmevoice_generic_backend for agentId: {agent_id}")
                    
#                     # Map response back to generic_acmevoice format for consistency
#                     mapped_response = {
#                         "status": "updated",
#                         "message": "Configuration saved successfully via acmevoice_generic_backend",
#                         "agentId": agent_id,
#                         "updated_fields": list(backend_update.keys()),
#                         "config": {
#                             "voice": updated_config.get("voice"),
#                             "language": updated_config.get("language"),
#                             "speed": updated_config.get("speed"),
#                             "temperature": updated_config.get("temperature"),
#                             "greeting": updated_config.get("greeting"),
#                             "prompt": updated_config.get("basePrompt"),  # Map basePrompt -> prompt
#                             "guardrails": updated_config.get("guardrails"),
#                             "companyName": updated_config.get("companyName"),
#                             "companyProfile": updated_config.get("companyProfile")
#                         }
#                     }
                    
#                     return JSONResponse(content=mapped_response)
#                 else:
#                     error_text = await response.text()
#                     logger.error(f"Error updating config in acmevoice_generic_backend: {response.status} - {error_text}")
#                     return JSONResponse(
#                         content={"error": f"Failed to update config: {error_text}"},
#                         status_code=response.status
#                     )
    
#     except aiohttp.ClientError as e:
#         logger.error(f"Network error connecting to acmevoice_generic_backend: {e}")
#         return JSONResponse(
#             content={"error": f"Failed to connect to acmevoice_generic_backend: {str(e)}"},
#             status_code=503
#         )
#     except Exception as e:
#         logger.error(f"Error updating config: {e}")
#         return JSONResponse(content={"error": str(e)}, status_code=500)

# @fastapi_app.get("/getToken")
# async def get_token(  # Generate LiveKit access token for client connections
#     identity: Optional[str] = None,
#     name: Optional[str] = None,
#     room: Optional[str] = None,
#     agentId: Optional[str] = None  # Agent ID to use for configuration
# ):
#     try:
#         if identity is None:  # Generate unique identity if not provided
#             identity = f"user-{uuid.uuid4()}"
        
#         if name is None:
#             name = "User"
        
#         if room is None:  # Generate unique room name if not provided
#             room_name = f"room-{uuid.uuid4().hex[:8]}"
#         else:
#             room_name = room

#         # If agentId is provided, encode it in the room name
#         # Format: room-{agentId}-{random} or just room-{random} if no agentId
#         if agentId:
#             room_name = f"room-{agentId}-{uuid.uuid4().hex[:8]}"
#             logger.info(f"Token generated with agentId: {agentId} for room: {room_name}")

#         token = api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET) \
#             .with_identity(identity) \
#             .with_name(name) \
#             .with_grants(api.VideoGrants(
#                 room_join=True,
#                 room=room_name,
#                 can_publish=True,
#                 can_subscribe=True,
#                 can_publish_data=True
#             ))
        
#         jwt = token.to_jwt()

#         logger.info(f"Token generated for identity={identity}, room={room_name}")
        
#         return JSONResponse(content={
#             "room": room_name,
#             "token": jwt
#         })
    
#     except Exception as e:
#         logger.error(f"Error generating token: {e}")
#         return JSONResponse(content={"error": str(e)}, status_code=500)

# class Language(Enum):  # Supported languages
#     ENGLISH = "english"
#     ARABIC = "arabic"
#     JAPANESE = "japanese"

# @dataclass
# class Note:  # Conversation notes/annotations
#     id: str
#     content: str
#     timestamp: str

# @dataclass
# class UserData:  # Session state and user context
#     ctx: JobContext
#     notes: List[Note] = field(default_factory=list)
#     user_name: Optional[str] = None  # Set to anonymous per-session ID
#     language_preference: Language = Language.ENGLISH
#     language_switch_lock: bool = False
#     participant: Dict[str, Any] = field(default_factory=dict)  # Anonymized participant snapshot
#     participant_id: Optional[str] = None  # Unique per-session ID
#     started_at_dt: Optional[datetime] = None  # For duration computation

# QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "documents")

# _qdrant_client = QdrantClient(  # Vector database client for knowledge base
#     url=os.getenv("QDRANT_URL"),
# )

# openai_client.api_key = os.getenv("OPENAI_API_KEY")  # For GPT-4o-mini classifier only

# def _get_query_embedding(text: str) -> List[float]:  # Generate 768D embedding using Gemini (MUST match acmevoice_generic_backend)
#     """
#     Generate 768-dimensional embedding using Gemini text-embedding-004 model.
    
#     CRITICAL: This must match the embedding model used in acmevoice_generic_backend!
#     - Backend uses: Gemini text-embedding-004 (768 dimensions)
#     - Task type: retrieval_query (optimized for search queries)
    
#     Args:
#         text: Input text to embed (user query)
        
#     Returns:
#         List[float]: 768-dimensional embedding vector
#     """
#     try:
#         if not GEMINI_API_KEY:
#             raise RuntimeError("GEMINI_API_KEY not set - cannot generate embeddings")
        
#         # Generate embedding using Gemini (same model as backend)
#         # task_type="retrieval_query" optimizes embeddings for search queries
#         result = genai.embed_content(
#             model="models/text-embedding-004",
#             content=text,
#             task_type="retrieval_query"  # Use retrieval_query for queries (backend uses retrieval_document for documents)
#         )
        
#         # Extract the embedding array from response
#         # Returns 768-dimensional float array
#         embedding = result['embedding']
        
#         logger.debug(f"[Embedding] Generated 768D embedding for query: {text[:50]}...")
#         return embedding
        
#     except Exception as e:
#         logger.error(f"[Embedding] Error generating Gemini embedding: {e}")
#         raise RuntimeError(f"Failed to generate embedding: {e}")

# def _create_kb_search_tool(agent_id: Optional[str] = None):
#     """Create the knowledge base search tool function with agent_id bound."""
    
#     @function_tool()
#     async def search_knowledge_base(query: str) -> str:
#         """
#         Search the knowledge base for relevant information to answer the user's query.
        
#         Use this tool whenever you need to find specific information from stored documents,
#         data, or knowledge that might help provide accurate answers to the user's questions.
#         This tool uses semantic search to find the most relevant information based on the query.
        
#         Use this tool for:
#         - Questions about specific information, facts, or details
#         - Requests for information that might be in stored documents
#         - Any query where factual, domain-specific, or stored knowledge would be helpful
#         - When the user asks about something that might be documented in the knowledge base
        
#         Do not use this tool for:
#         - General greetings or casual conversation
#         - Simple acknowledgments or confirmations
#         - Questions that can be answered with general knowledge
        
#         Args:
#             query: The search query or question to search for in the knowledge base
        
#         Returns:
#             str: Relevant information from the knowledge base, or a message if no results found
#         """
#         return await _search_knowledge_base(query, agent_id=agent_id)
    
#     return search_knowledge_base

# async def _search_knowledge_base(query: str, agent_id: Optional[str] = None) -> str:
#     """
#     Internal function to search Qdrant knowledge base using semantic search.
    
#     Args:
#         query: Search query text (user's question/request)
#         agent_id: Optional agent ID to filter results (required for proper data isolation)
    
#     Returns:
#         str: Relevant information from knowledge base or error message
#     """
#     try:
#         logger.info(f"[Qdrant KB] Searching knowledge base for query: {query}, agentId: {agent_id}")
        
#         # Build filter conditions
#         filter_conditions = []
#         if agent_id:
#             # Add agentId filter for proper data isolation
#             filter_conditions.append(
#                 FieldCondition(key="agentId", match=MatchValue(value=agent_id))
#             )
#         else:
#             logger.warning("[Qdrant KB] ⚠️ No agentId provided - searching all documents (not recommended)")
        
#         # Generate 768D Gemini embedding for semantic search
#         query_vec = await asyncio.to_thread(_get_query_embedding, query)

#         # Build search parameters
#         search_kwargs = {
#             "collection_name": QDRANT_COLLECTION,
#             "query_vector": query_vec,
#             "limit": 3,
#             "search_params": SearchParams(
#                 hnsw_ef=128,
#                 exact=False
#             ),
#         }
        
#         # Add filter if agentId is provided
#         if agent_id and filter_conditions:
#             search_kwargs["query_filter"] = Filter(must=filter_conditions)
#             logger.info(f"[Qdrant KB] Filtering by agentId: {agent_id}")

#         results = await asyncio.to_thread(  # Semantic search using HNSW
#             _qdrant_client.search,
#             **search_kwargs
#         )

#         if not results:
#             logger.info(f"[Qdrant KB] No relevant results found (agentId: {agent_id or 'all'})")
#             return "No relevant information found in the knowledge base."

#         snippets = []  # Extract text from results
#         for r in results:
#             payload = r.payload or {}
#             title = payload.get("title", "").strip()
#             description = payload.get("description", "").strip()
            
#             # Combine title and description
#             if title and description:
#                 txt = f"{title}\n\n{description}"
#             elif title:
#                 txt = title
#             elif description:
#                 txt = description
#             else:
#                 continue  # Skip if no content
            
#             snippets.append(txt.strip())
        
#         if not snippets:
#             return "No relevant information found in the knowledge base."

#         combined = "\n---\n".join(snippets)
#         logger.info(f"[Qdrant KB] Found {len(snippets)} semantic matches (agentId: {agent_id or 'all'})")
        
#         return f"{combined[:1200]}"  # Truncate to 1200 chars
    
#     except Exception as e:
#         logger.error(f"[Qdrant KB] Error retrieving information: {e}")
#         return f"Error retrieving information: {e}"


# async def should_use_knowledge_base(query: str) -> bool:
#     """
#     Classify if a query needs knowledge base search using GPT-4o-mini.
    
#     This acts as a fast-path pre-filter to skip KB search for obvious non-KB queries
#     (greetings, acknowledgments, very short responses) to save costs and latency.
    
#     Args:
#         query: User's query text
        
#     Returns:
#         bool: True if KB search might be needed, False for obvious non-KB queries
#     """
#     try:
#         logger.info(f"[KB Classifier] 🔍 Analyzing query: '{query}'")
        
#         response = await asyncio.to_thread(  # Call OpenAI for YES/NO classification
#             openai_client.chat.completions.create,
#             model="gpt-4o-mini",
#             messages=[
#                 {
#                     "role": "system",
#                     "content": """You are a query classifier for an AI assistant with access to a knowledge base.

# Your job: Determine if the user's query requires searching the knowledge base for stored information.

# **Search KB (Reply "YES") when query:**
# - Asks about specific information, facts, or details
# - Requests information that might be in stored documents
# - Needs factual, domain-specific, or stored knowledge
# - Asks about something that might be documented
# - Requires specific data, policies, procedures, or information
# - Needs details about products, services, or entities
# - Asks "what", "how", "where", "when", "who" questions about specific topics

# **Don't search KB (Reply "NO") when query:**
# - Is a greeting (Hello, Hi, Good morning, Hey)
# - Is a thanks/acknowledgment (Thank you, Thanks, Okay, Sure)
# - Is a clarification request (Can you repeat? What did you say?)
# - Is casual chat (How are you? Nice talking to you)
# - Is a language switching request
# - Is a very short response (Yes, No, Hmm, OK)
# - Is a simple confirmation or agreement
# - Can be answered with general knowledge or conversation

# **IMPORTANT:** 
# - Reply ONLY with "YES" or "NO" (nothing else)
# - Works for all languages (English, Arabic, Japanese, etc.)
# - When uncertain, prefer "YES" (better to search than miss info)
# - Focus on whether the query needs specific stored information vs general conversation

# Examples:
# "What are your services?" → YES
# "Tell me about your products" → YES
# "What is the price?" → YES
# "What are your policies?" → YES
# "Hello, how are you?" → NO
# "Thank you so much" → NO
# "Can you repeat that?" → NO
# "Yes, that's correct" → NO
# "Okay" → NO"""
#                 },
#                 {
#                     "role": "user",
#                     "content": query
#                 }
#             ],
#             temperature=0.1,
#             max_tokens=5,
#             timeout=5.0
#         )
        
#         answer = response.choices[0].message.content.strip().upper()
#         needs_kb = (answer == "YES")
        
#         if needs_kb:
#             logger.info(f"[KB Classifier] ✅ MIGHT NEED KB - LLM will decide via function tool")
#         else:
#             logger.info(f"[KB Classifier] ❌ OBVIOUS NON-KB - Skipping KB search (greeting/acknowledgment)")
        
#         return needs_kb
        
#     except asyncio.TimeoutError:
#         logger.warning(f"[KB Classifier] ⏱️ TIMEOUT - Defaulting to let LLM decide")
#         return True  # Let LLM decide via function tool
        
#     except Exception as e:
#         logger.warning(f"[KB Classifier] ⚠️ ERROR: {e} - Defaulting to let LLM decide")
#         return True  # Let LLM decide via function tool


# class AcmevoiceAgent(Agent):  # AI agent with hybrid KB (Realtime API + GPT-4o-mini classifier + Qdrant RAG)
    
#     def __init__(self, config=None, agent_id: Optional[str] = None) -> None:  # Initialize with config (loads from MongoDB if None)
#         if config is None:
#             config = load_config(agent_id=agent_id)
        
#         # Get all configuration values from database (all dynamic, no hardcoding)
#         base_prompt = config.get("prompt", "")
#         guardrails = config.get("guardrails", "")
#         company_name = config.get("companyName", "")
#         company_profile = config.get("companyProfile", "")
        
#         # Get TTS configuration
#         configured_voice = config.get("voice")
#         configured_language = config.get("language")
#         configured_speed = config.get("speed", 1.0)
        
#         # Build system prompt with company context (generic, domain-agnostic)
#         instructions = _build_system_prompt(
#             base_prompt=base_prompt,
#             company_name=company_name,
#             company_profile=company_profile,
#             guardrails=guardrails
#         )
        
#         # Log the prompt being used for debugging
#         if instructions:
#             prompt_preview = instructions[:200] if len(instructions) > 200 else instructions
#             logger.info(f"[AcmevoiceAgent.__init__] Using prompt (preview): {prompt_preview}...")
#             if company_name:
#                 logger.info(f"[AcmevoiceAgent.__init__] ✅ Company context included: {company_name}")
#         else:
#             logger.warning("[AcmevoiceAgent.__init__] ⚠️ WARNING: No prompt found in config!")
        
#         # Log TTS configuration
#         logger.info(f"[AcmevoiceAgent.__init__] TTS Configuration:")
#         logger.info(f"  - Voice: {configured_voice}")
#         logger.info(f"  - Language: {configured_language}")
#         logger.info(f"  - Speed: {configured_speed}")
        
#         # Add note about KB tool availability (tool will be available via function calling)
#         instructions += "\n\nYou have access to a knowledge base search tool (search_knowledge_base). Use this tool whenever you need to find specific information, facts, or details from stored documents or knowledge that would help answer the user's question. The tool searches through available documents using semantic search to find the most relevant information. Use it proactively when users ask questions that might be answered by information in the knowledge base."
        
#         logger.info("Initializing AcmevoiceAgent with HYBRID KB (Realtime API + Tool-based KB Search)")
        
#         # Create KB search tool with agent_id bound
#         kb_tool = _create_kb_search_tool(agent_id)
        
#         # Store tool and agent_id for later use
#         self._kb_tool = kb_tool
#         self._agent_id = agent_id
        
#         super().__init__(  # Initialize with LLM, TTS, and VAD
#             instructions=instructions,
            
#             llm=openai.realtime.RealtimeModel(  # OpenAI Realtime for voice conversation
#                 modalities=["text", "audio"],
#                 temperature=config.get("temperature"),
#                 turn_detection={  # Server-side VAD for fast responses
#                     "type": "server_vad",
#                     "threshold": 0.5,
#                     "prefix_padding_ms": 300,
#                     "silence_duration_ms": 500,
#                 },
#             ),
            
#             tts=google.TTS(  # Google TTS for Arabic/English/Japanese
#                 voice_name=configured_voice or "en-IN-Chirp3-HD-Sulafat",  # Default fallback
#                 language=configured_language or "en-IN",  # Default fallback
#                 speaking_rate=configured_speed,
#             ),
            
#             vad=silero.VAD.load(  # Silero VAD for speech detection
#                 activation_threshold=1.2,
#                 min_silence_duration=1.1
#             ),
#             #  fnc_ctx=[kb_tool],  # Register KB search tool - LLM will call it when needed
#         )
        
#         logger.info("✅ Knowledge base search tool created - will be registered when session starts")

#     async def _set_language_directive(self, lang_pref: Language):  # Switch language (updates chat context + TTS)
#         try:
#             chat_ctx = self.chat_ctx.copy()
            
#             chat_ctx.items = [i for i in chat_ctx.items if not (i.role == "system" and "respond in" in i.content.lower())]  # Remove old language directives
            
#             if lang_pref == Language.ARABIC:  # Switch to Arabic
#                 chat_ctx.add_message(role="system", content="You should now respond in Arabic.")
#                 self.tts.voice_name = "ar-XA-Chirp3-HD-Achernar"
#                 self.tts.language = "ar-XA"
#                 logger.info("Language switched to Arabic")
            
#             elif lang_pref == Language.JAPANESE:  # Switch to Japanese
#                 chat_ctx.add_message(role="system", content="You should now respond in Japanese.")
#                 self.tts.voice_name = "ja-JP-Chirp3-HD-Achernar"
#                 self.tts.language = "ja-JP"
#                 logger.info("Language switched to Japanese")
            
#             else:  # Switch to English
#                 chat_ctx.add_message(role="system", content="You should now respond in English.")
#                 self.tts.voice_name = "en-IN-Chirp3-HD-Sulafat"
#                 self.tts.language = "en-IN"
#                 logger.info("Language switched to English")

#             await self.update_chat_ctx(chat_ctx)
            
#         except Exception as e:
#             logger.error(f"Error setting language directive: {e}")

#     # ========================================
#     # SESSION LIFECYCLE EVENTS
#     # ========================================
    
#     async def on_enter(self) -> None:
#         """
#         Called when agent session starts (agent joins the room).
        
#         This method:
#         1. Registers KB search tool with the session
#         2. Loads dynamic configuration (prompt, guardrails, greeting)
#         3. Adds system prompt to chat context
#         4. Sends customizable greeting to the user
#         5. Sets up initial conversation state
#         """
#         try:
#             logger.info("Agent session started - on_enter() called")
            
#             # Register KB search tool with the chat context
#             # For OpenAI Realtime API, tools are registered via the chat context
#             if hasattr(self, '_kb_tool') and self._kb_tool:
#                 try:
#                     # Try to register the tool via chat context
#                     # Livekit agents may register tools through the chat context
#                     chat_ctx = self.chat_ctx.copy()
                    
#                     # Check if chat context has a function registry
#                     if hasattr(chat_ctx, 'register_tool'):
#                         chat_ctx.register_tool(self._kb_tool)
#                         await self.update_chat_ctx(chat_ctx)
#                         logger.info("✅ KB search tool registered via chat context")
#                     elif hasattr(self, 'register_tool'):
#                         self.register_tool(self._kb_tool)
#                         logger.info("✅ KB search tool registered via agent")
#                     else:
#                         # For now, log that tool is available but may need manual registration
#                         logger.info("ℹ️ KB search tool is available - OpenAI Realtime may auto-detect function_tool decorated functions")
#                         logger.info("ℹ️ Tool will be called automatically when LLM decides it's needed")
#                 except Exception as e:
#                     logger.error(f"❌ Error registering KB tool: {e}")
#                     logger.info("ℹ️ Continuing without explicit tool registration - tool may still work via function_tool decorator")
            
#             # Create a copy of current chat context
#             chat_ctx = self.chat_ctx.copy()
            
#             # Load latest configuration from MongoDB
#             # Try to get agent_id from session userdata if available
#             agent_id = None
#             if hasattr(self.session, 'userdata') and self.session.userdata:
#                 agent_id = getattr(self.session.userdata, "agentId", None)
            
#             config = load_config(agent_id=agent_id)
            
#             # Get all configuration values from database (all dynamic, no hardcoding)
#             base_prompt = config.get("prompt", "")
#             guardrails = config.get("guardrails", "")
#             company_name = config.get("companyName", "")
#             company_profile = config.get("companyProfile", "")
            
#             # Build system prompt with company context (generic, domain-agnostic)
#             full_prompt = _build_system_prompt(
#                 base_prompt=base_prompt,
#                 company_name=company_name,
#                 company_profile=company_profile,
#                 guardrails=guardrails
#             )
            
#             # Log the prompt being used in on_enter
#             if full_prompt:
#                 prompt_preview = full_prompt[:200] if len(full_prompt) > 200 else full_prompt
#                 logger.info(f"[on_enter] ✅ Using prompt from config (preview): {prompt_preview}...")
#                 if company_name:
#                     logger.info(f"[on_enter] ✅ Company context included: {company_name}")
#             else:
#                 logger.error("[on_enter] ❌ ERROR: No prompt found in config!")
            
#             # CRITICAL: Update TTS voice and language from config
#             # This ensures the agent uses the correct voice/language from agent configuration
#             configured_voice = config.get("voice")
#             configured_language = config.get("language")
#             configured_speed = config.get("speed", 1.0)
            
#             if configured_voice:
#                 self.tts.voice_name = configured_voice
#                 logger.info(f"[on_enter] ✅ TTS voice updated to: {configured_voice}")
#             else:
#                 logger.warning(f"[on_enter] ⚠️  No voice in config, using default: {self.tts.voice_name}")
            
#             if configured_language:
#                 self.tts.language = configured_language
#                 logger.info(f"[on_enter] ✅ TTS language updated to: {configured_language}")
#             else:
#                 logger.warning(f"[on_enter] ⚠️  No language in config, using default: {self.tts.language}")
            
#             if configured_speed:
#                 self.tts.speaking_rate = configured_speed
#                 logger.info(f"[on_enter] ✅ TTS speed updated to: {configured_speed}")
            
#             # Clear any existing system prompts to avoid conflicts
#             # Remove old system messages that might contain legacy prompts
#             chat_ctx.items = [i for i in chat_ctx.items if i.role != "system"]
            
#             # Add the new system prompt from configuration (with company context)
#             chat_ctx.add_message(role="system", content=full_prompt)
#             await self.update_chat_ctx(chat_ctx)
#             logger.info("✅ System prompt from agent configuration added to chat context")

#             # Detect configured language and set initial language preference
#             # This fixes the issue where agent starts in wrong language
#             ud = self.session.userdata
            
#             # Set language preference based on configured language
#             # This determines which language the agent should use by default
#             if configured_language and configured_language.startswith("ar"):
#                 # Arabic configured
#                 ud.language_preference = Language.ARABIC
#                 # Don't add system message for Arabic - let the prompt handle it
#                 # The TTS is already set to Arabic above
#                 logger.info(f"[on_enter] ✅ Initial language preference set to ARABIC (from config: {configured_language})")
#                 logger.info(f"[on_enter] ✅ TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             elif configured_language and configured_language.startswith("ja"):
#                 # Japanese configured
#                 ud.language_preference = Language.JAPANESE
#                 logger.info(f"[on_enter] ✅ Initial language preference set to JAPANESE (from config: {configured_language})")
#                 logger.info(f"[on_enter] ✅ TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             elif configured_language and configured_language.startswith("en"):
#                 # English configured
#                 ud.language_preference = Language.ENGLISH
#                 logger.info(f"[on_enter] ✅ Initial language preference set to ENGLISH (from config: {configured_language})")
#                 logger.info(f"[on_enter] ✅ TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             else:
#                 # Unknown language, default to English
#                 ud.language_preference = Language.ENGLISH
#                 logger.warning(f"[on_enter] ⚠️  Unknown language in config: {configured_language}, defaulting to ENGLISH")
#                 logger.warning(f"[on_enter] ⚠️  TTS settings: voice={self.tts.voice_name}, language={self.tts.language}")

#             # Get greeting from config and build with company name (if available)
#             base_greeting = config.get("greeting", "")
#             greet = _build_greeting(greeting=base_greeting, company_name=company_name)
            
#             # Send greeting to user with interruption support
#             # allow_interruptions=True allows user to speak while greeting is playing
#             await self.session.say(greet, allow_interruptions=True)
#             logger.info(f"Greeting sent: {greet}")
#             if company_name:
#                 logger.info(f"[on_enter] ✅ Greeting includes company name: {company_name}")
            
#             # Add greeting to chat context for continuity
#             # This helps the agent remember what it just said
#             chat_ctx.add_message(role="assistant", content=greet)
#             await self.update_chat_ctx(chat_ctx)

#             # Log the anonymized participant ID for debugging / tracking
#             pid = getattr(self.session.userdata, "participant_id", None)
#             logger.info(f"[GREETING] participant_id={pid}, language_preference={ud.language_preference.value}")

            
#         except Exception as e:
#             # Log error with full traceback for debugging
#             logger.error(f"Error in on_enter: {e}", exc_info=True)

#     async def on_transcript(self, segment) -> None:  # Handle user transcript with KB retrieval + language switching
#         try:
#             ud = self.session.userdata
            
#             if ud.language_switch_lock:  # Skip if language switching in progress
#                 await super().on_transcript(segment)
#                 return
            
#             lang_code = (segment.language or "").lower()
#             transcript_text = segment.text.strip()
            
#             logger.info(f"[Transcript] 🎤 User said: '{transcript_text}' | Language: {lang_code}")

#             # Smart pre-filter: Use classifier for cost optimization and performance monitoring
#             # This provides insights into query patterns and helps optimize KB usage
#             # Note: The LLM still has full control via function tools - classifier is for analytics/optimization
#             word_count = len(transcript_text.split())
            
#             # Only use classifier for queries with 3+ words (shorter queries are usually obvious)
#             if word_count >= 3:
#                 needs_kb = await should_use_knowledge_base(transcript_text)
                
#                 if not needs_kb:
#                     # Fast-path: Obvious non-KB query (greeting, acknowledgment, etc.)
#                     # Classifier suggests this doesn't need KB, but LLM still has tool available
#                     # This helps with cost optimization and performance monitoring
#                     logger.info(f"[KB Pipeline] ⚡ FAST-PATH: Classifier suggests non-KB query (greeting/acknowledgment)")
#                     logger.info(f"[KB Pipeline] ℹ️ LLM still has KB tool available - will decide based on context")
#                 else:
#                     # Normal path: Query might need KB - let LLM decide via function tool
#                     logger.info(f"[KB Pipeline] 🔄 NORMAL-PATH: Query might need KB - LLM will decide via function tool")
#             else:
#                 # Very short queries (1-2 words) - usually greetings/acknowledgments
#                 # Skip classifier (saves API call) - let LLM handle directly
#                 logger.info(f"[KB Pipeline] ⚡ FAST-PATH: Short query ({word_count} words) - skipping classifier")

#             if lang_code.startswith("ar") and ud.language_preference != Language.ARABIC:  # Detect Arabic switch
#                 if any('\u0600' <= char <= '\u06FF' for char in transcript_text):  # Validate Arabic characters
#                     logger.info("[Language] 🌍 Switching to ARABIC")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.ARABIC
#                     await self._set_language_directive(Language.ARABIC)
#                     await self.session.say("حسنًا، الآن سنتحدث باللغة العربية.", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("ja") and ud.language_preference != Language.JAPANESE:  # Detect Japanese switch
#                 if any('\u3040' <= char <= '\u309F' or '\u30A0' <= char <= '\u30FF' or '\u4E00' <= char <= '\u9FAF' for char in transcript_text):  # Validate Japanese characters
#                     logger.info("[Language] 🌍 Switching to JAPANESE")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.JAPANESE
#                     await self._set_language_directive(Language.JAPANESE)
#                     await self.session.say("わかりました。日本語で続けます。", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("en") and ud.language_preference != Language.ENGLISH:  # Detect English switch
#                 logger.info("[Language] 🌍 Switching to ENGLISH")
                
#                 ud.language_switch_lock = True
#                 ud.language_preference = Language.ENGLISH
#                 await self._set_language_directive(Language.ENGLISH)
#                 await self.session.say("Sure, I'll continue in English.", allow_interruptions=True)
#                 await asyncio.sleep(1)
#                 ud.language_switch_lock = False

#             await super().on_transcript(segment)  # Pass to parent for agent processing
            
#         except Exception as e:
#             logger.error(f"[Transcript] ❌ ERROR in on_transcript: {e}", exc_info=True)
#             await super().on_transcript(segment)  # Continue even on error (graceful degradation)

# def _participant_snapshot(p) -> Dict[str, Any]:  # Create anonymized participant snapshot with fresh session ID
#     attrs = {}
#     try:
#         attrs = dict(getattr(p, "attributes", {}) or {})
#     except Exception:
#         attrs = {}
#     return {
#         "participant_id": str(uuid.uuid4()),
#         "identity": getattr(p, "identity", None),
#         "metadata": getattr(p, "metadata", None),
#         "attributes": attrs,
#         "joined_at": _now_iso_utc(),
#     }

# def save_session_to_mongo(session, room_name: str) -> Optional[str]:  # Persist anonymized session to MongoDB
#     try:
#         with MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000) as client:
#             db = client[MONGO_DB]
#             collection = db[MONGO_COLLECTION]

#             started_iso = (session.userdata.started_at_dt.isoformat(timespec="seconds").replace("+00:00", "Z")
#                            if session.userdata.started_at_dt else _now_iso_utc())
#             ended_iso = _now_iso_utc()

#             try:  # Calculate session duration
#                 duration_seconds = int(
#                     (datetime.fromisoformat(ended_iso.replace("Z","+00:00")) -
#                      datetime.fromisoformat(started_iso.replace("Z","+00:00"))).total_seconds()
#                 )
#             except Exception:
#                 duration_seconds = 0

#             participant = session.userdata.participant or {}
#             participant_id = session.userdata.participant_id or participant.get("participant_id") or str(uuid.uuid4())

#             doc = {  # Build session document
#                 "session_id": str(uuid.uuid4()),
#                 "room": {"name": room_name},
#                 "agent_identity": os.getenv("AGENT_IDENTITY"),

#                 "participant": {
#                     "participant_id": participant_id,
#                     "identity": participant.get("identity"),
#                     "metadata": participant.get("metadata"),
#                     "attributes": participant.get("attributes"),
#                     "joined_at": participant.get("joined_at"),
#                 },

#                 "language_preference": (
#                     session.userdata.language_preference.value
#                     if getattr(session.userdata, "language_preference", None) else None
#                 ),

#                 "transcript": _build_transcript_from_history(session),

#                 "started_at": started_iso,
#                 "ended_at": ended_iso,
#                 "duration": {"seconds": duration_seconds, "hms": _hms(duration_seconds)},
#             }

#             res = collection.insert_one(doc)
#             logger.info(f"[Mongo] ✅ Session data successfully saved to MongoDB!")
#             logger.info(f"[Mongo] Database: {MONGO_DB}, Collection: {MONGO_COLLECTION}")
#             logger.info(f"[Mongo] Document ID: {res.inserted_id}")
#             logger.info(f"[Mongo] Participant ID: {participant_id}, Room: {room_name}")
#             return str(res.inserted_id)
#     except Exception as e:
#         logger.error(f"[Mongo] Failed to save session: {e}")
#         return None


# async def entrypoint(ctx: JobContext):  # Main entrypoint: connect to room, start agent, manage lifecycle
#     try:
#         logger.info("Connecting to room...")
#         await ctx.connect()
#         logger.info("Connected to room successfully")

#         participant = await ctx.wait_for_participant()  # Wait for participant and assign anonymous ID
#         snap = _participant_snapshot(participant)
#         participant_id = snap["participant_id"]
#         logger.info(f"[PARTICIPANT:init] identity={snap.get('identity')} | assigned_id={participant_id}")

#         background_audio = BackgroundAudioPlayer(  # Setup ambient and thinking sounds
#             ambient_sound=AudioConfig(BuiltinAudioClip.OFFICE_AMBIENCE, volume=1.5),
#             thinking_sound=[
#                 AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=0.8),
#                 AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=0.7),
#             ],
#         )
        
#         session = AgentSession(  # Create session with preemptive generation for faster responses
#             userdata=UserData(ctx=ctx),
#             preemptive_generation=True,
#         )
#         session.userdata.participant = snap
#         session.userdata.participant_id = participant_id
#         session.userdata.user_name = participant_id  # Legacy field (anonymous ID)
#         session.userdata.started_at_dt = datetime.now(timezone.utc)

#         logger.info("Starting agent session...")
        
#         # Try to get agent_id from room name (format: room-{agentId}-{random})
#         # or from room metadata, or environment variable
#         agent_id = None
        
#         # First, try to extract from room name
#         # Format: room-{agentId}-{random8chars}
#         # Example: room-1733749200000-a1b2c3d4
#         if ctx.room and hasattr(ctx.room, 'name') and ctx.room.name:
#             room_name = ctx.room.name
#             logger.info(f"Attempting to extract agentId from room name: {room_name}")
#             # Check if room name matches the pattern: room-{agentId}-{random}
#             if room_name.startswith("room-"):
#                 # Remove "room-" prefix
#                 remaining = room_name[5:]  # "room-" is 5 characters
#                 # Split by last hyphen to separate agentId and random suffix
#                 # The random suffix is always 8 hex characters
#                 last_hyphen_idx = remaining.rfind("-")
#                 if last_hyphen_idx > 0:
#                     potential_agent_id = remaining[:last_hyphen_idx]
#                     random_suffix = remaining[last_hyphen_idx + 1:]
#                     # Validate: random suffix should be 8 hex characters
#                     # AgentId can be any string (typically numeric timestamp)
#                     if len(random_suffix) == 8 and all(c in '0123456789abcdef' for c in random_suffix.lower()):
#                         agent_id = potential_agent_id
#                         logger.info(f"Extracted agentId '{agent_id}' from room name: {room_name}")
        
#         # Second, try room metadata
#         if not agent_id and ctx.room and hasattr(ctx.room, 'metadata') and ctx.room.metadata:
#             try:
#                 import json
#                 metadata = json.loads(ctx.room.metadata) if isinstance(ctx.room.metadata, str) else ctx.room.metadata
#                 if isinstance(metadata, dict):
#                     agent_id = metadata.get("agentId")
#                 if agent_id:
#                     logger.info(f"Extracted agentId from room metadata: {agent_id}")
#             except Exception as e:
#                 logger.debug(f"Could not parse room metadata: {e}")
        
#         # Fallback to environment variable
#         if not agent_id:
#             agent_id = os.getenv("AGENT_ID")
#             if agent_id:
#                 logger.info(f"Using agentId from environment variable: {agent_id}")
        
#         # Store agent_id in session userdata for later use
#         if agent_id:
#             session.userdata.agentId = agent_id
#             logger.info(f"✅ Using agent configuration for agentId: {agent_id}")
#         else:
#             # Agent ID is required - all agents must be created through acmevoice_generic_backend
#             error_msg = "agentId is required but not found. Please ensure agentId is passed in the room name or metadata."
#             logger.error(error_msg)
#             raise RuntimeError(error_msg)
        
#         # Load configuration and log details
#         logger.info(f"[ENTRYPOINT] Loading configuration for agentId: {agent_id}")
#         current_config = load_config(agent_id=agent_id)
        
#         # Log loaded configuration details
#         logger.info(f"[ENTRYPOINT] Configuration loaded successfully:")
#         logger.info(f"  - Language: {current_config.get('language', 'N/A')}")
#         logger.info(f"  - Voice: {current_config.get('voice', 'N/A')}")
#         logger.info(f"  - Speed: {current_config.get('speed', 'N/A')}")
#         logger.info(f"  - Temperature: {current_config.get('temperature', 'N/A')}")
#         logger.info(f"  - Has prompt: {'Yes' if current_config.get('prompt') else 'No'}")
#         logger.info(f"  - Has greeting: {'Yes' if current_config.get('greeting') else 'No'}")

        
#         await session.start(
#             agent=AcmevoiceAgent(config=current_config, agent_id=agent_id),
#             room=ctx.room,
#             room_input_options=RoomInputOptions(
#                 noise_cancellation=noise_cancellation.BVCTelephony(),  # Telephony-optimized noise cancellation
#             ),
#         )
        
#         try:  # Start background audio (optional, non-blocking)
#             await background_audio.start(room=ctx.room, agent_session=session)
#             logger.info("Background audio started")
#         except Exception as e:
#             logger.warning(f"Failed to start background audio: {e}")
        
#         try:  # Keep session alive until room closes
#             while ctx.room is not None and not getattr(ctx.room, "is_closed", False):
#                 await asyncio.sleep(1)
#         finally:
#             try:  # Save session on exit
#                 logger.info("[Mongo] Attempting to save session data...")
#                 room_name = ctx.room.name if ctx.room else "unknown-room"
#                 await asyncio.to_thread(save_session_to_mongo, session, room_name)
#             except Exception as e:
#                 logger.error(f"[Mongo] ❌ Failed to save session: {e}", exc_info=True)
#             try:  # Cleanup audio + session
#                 await background_audio.aclose()
#                 logger.info("Background audio stopped")
#             except Exception as e:
#                 logger.warning(f"Error stopping background audio: {e}")
#             try:
#                 await session.aclose()
#             except Exception:
#                 pass
                
#     except Exception as e:
#         logger.error(f"Error in entrypoint: {e}", exc_info=True)
#         raise

# if __name__ == "__main__":
#     import threading
#     import uvicorn

#     def run_fastapi():  # Run FastAPI server in separate thread for token generation and config management
#         uvicorn.run(
#             fastapi_app,
#             host="0.0.0.0",
#             port=int(os.getenv("PORT", 9000)),
#             log_level="info"
#         )

#     threading.Thread(target=run_fastapi, daemon=True).start()  # Start FastAPI in daemon thread
#     logger.info("FastAPI server started on port 9000")
#     logger.info("Available endpoints: /getToken, /config (GET/POST)")

#     room_name = os.getenv("ROOM_NAME", "realestate-room")  # Configure from environment
#     agent_identity = os.getenv("AGENT_IDENTITY", f"real-estate-collect-{uuid.uuid4().hex[:8]}")

#     logger.info(f"Starting agent with room={room_name}, identity={agent_identity}")

#     cli.run_app(  # Launch LiveKit agent worker
#         WorkerOptions(
#             entrypoint_fnc=entrypoint,
#         )
#     )





# ========================================12/11/25========================================implementation=====





import logging  
import uuid  
import asyncio 
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
import os  
from dotenv import load_dotenv 
import json
import aiohttp

import urllib.parse
from pymongo import MongoClient
from datetime import datetime, timezone

from livekit.agents import JobContext, WorkerOptions, cli, RoomInputOptions
from livekit.agents import Agent, AgentSession
from livekit.agents.llm import function_tool  
from livekit.agents import BackgroundAudioPlayer, AudioConfig, BuiltinAudioClip  
from livekit.plugins import google, silero  
from livekit.plugins import openai, noise_cancellation  
from livekit import api  

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

import openai as openai_client
import google.generativeai as genai

from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchText, MatchValue, SearchParams

def _now_iso_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def _hms(total_seconds: int) -> str:
    h, rem = divmod(total_seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

fastapi_app = FastAPI()

fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("acmevoice-agent1")
logger.setLevel(logging.INFO)

load_dotenv()
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key.json"

LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    logger.info("Gemini API configured for embeddings")
else:
    logger.warning("GEMINI_API_KEY not set - KB embeddings will fail!")

if not LIVEKIT_API_KEY or not LIVEKIT_API_SECRET:
    raise RuntimeError("LIVEKIT_API_KEY and LIVEKIT_API_SECRET must be set as environment variables.")

DB_USERNAME = os.getenv("DB_USERNAME", "admin")
DB_PASSWORD = os.getenv("DB_PASSWORD", "AcmeaiPharma@123")
DB_HOST = os.getenv("DB_HOST", "203.0.113.10")
DB_PORT = os.getenv("DB_PORT", "27017")
DB_NAME = os.getenv("DB_NAME", "acmevoice_db")
AGENTS_DB_NAME = os.getenv("AGENTS_DB_NAME", os.getenv("DB_NAME", "acmevoice_db"))
MONGO_AUTHDB = os.getenv("MONGO_AUTHDB", "admin")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "acmevoice_sessions")

MONGODB_URI = os.getenv("MONGODB_URI")
if MONGODB_URI:
    if '@' in MONGODB_URI:
        parts_after_at = MONGODB_URI.split('@', 1)[1]
        if '/' in parts_after_at:
            host_and_rest = parts_after_at.split('/', 1)
            if len(host_and_rest) == 2:
                host_port = host_and_rest[0]
                db_and_query = host_and_rest[1]
                if db_and_query.startswith('?'):
                    query_part = db_and_query
                    credentials_part = MONGODB_URI.split('@')[0]
                    MONGO_URI = f"{credentials_part}@{host_port}/{DB_NAME}{query_part}"
                else:
                    db_part = db_and_query.split('?')[0]
                    if db_part:
                        DB_NAME = db_part
                    MONGO_URI = MONGODB_URI
        else:
            credentials_part = MONGODB_URI.split('@')[0]
            MONGO_URI = f"{credentials_part}@{parts_after_at}/{DB_NAME}?authSource={MONGO_AUTHDB}"
    else:
        _u = urllib.parse.quote_plus(DB_USERNAME)
        _p = urllib.parse.quote_plus(DB_PASSWORD)
        MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{DB_NAME}?authSource={MONGO_AUTHDB}"

else:
    _u = urllib.parse.quote_plus(DB_USERNAME)
    _p = urllib.parse.quote_plus(DB_PASSWORD)
    MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{DB_NAME}?authSource={MONGO_AUTHDB}"

if not os.getenv("AGENTS_DB_NAME"):
    AGENTS_DB_NAME = DB_NAME

if '@' in MONGO_URI and '/' in MONGO_URI.split('@')[1]:
    uri_parts = MONGO_URI.split('@')
    if len(uri_parts) == 2:
        credentials = uri_parts[0]
        host_and_rest = uri_parts[1]
        host_db_split = host_and_rest.split('/', 1)
        if len(host_db_split) == 2:
            host_port = host_db_split[0]
            db_and_query = host_db_split[1]
            if '?' in db_and_query:
                query_part = '?' + db_and_query.split('?', 1)[1]
            else:
                query_part = f"?authSource={MONGO_AUTHDB}"
            AGENTS_MONGO_URI = f"{credentials}@{host_port}/{AGENTS_DB_NAME}{query_part}"
        else:
            _u = urllib.parse.quote_plus(DB_USERNAME)
            _p = urllib.parse.quote_plus(DB_PASSWORD)
            AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"
    else:
        _u = urllib.parse.quote_plus(DB_USERNAME)
        _p = urllib.parse.quote_plus(DB_PASSWORD)
        AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"
else:
    _u = urllib.parse.quote_plus(DB_USERNAME)
    _p = urllib.parse.quote_plus(DB_PASSWORD)
    AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"

AGENTS_COLLECTION_NAME = "agents"

logger.info(f"[CONFIG] MongoDB URI: {MONGO_URI.split('@')[0]}@*** (database: {DB_NAME})")
logger.info(f"[CONFIG] Agents MongoDB URI: {AGENTS_MONGO_URI.split('@')[0]}@*** (database: {AGENTS_DB_NAME}, collection: {AGENTS_COLLECTION_NAME})")

ACMEVOICE_BACKEND_API_URL = os.getenv("ACMEVOICE_BACKEND_API_URL", "https://api.example.com/api")

def load_config(agent_id: Optional[str] = None):  
    try:
        if agent_id:
            db_name = AGENTS_DB_NAME
            if not db_name:
                uri_parts = AGENTS_MONGO_URI.split('/')
                if len(uri_parts) > 3:
                    db_part = uri_parts[-1].split('?')[0]
                    if db_part:
                        db_name = db_part
                if not db_name:
                    db_name = "acmevoice_db"
            
            logger.info(f"[CONFIG LOAD] Attempting to load agent configuration")
            logger.info(f"[CONFIG LOAD] agentId: {agent_id}")
            uri_for_log = AGENTS_MONGO_URI
            if '@' in uri_for_log:
                parts = uri_for_log.split('@')
                if len(parts) == 2:
                    uri_for_log = f"mongodb://***@{parts[1]}"
            logger.info(f"[CONFIG LOAD] MongoDB URI: {uri_for_log}")
            logger.info(f"[CONFIG LOAD] Database: {db_name}")
            logger.info(f"[CONFIG LOAD] Collection: {AGENTS_COLLECTION_NAME}")
            logger.info(f"[CONFIG LOAD] Expected location: {db_name}.{AGENTS_COLLECTION_NAME} (must match acmevoice_generic_backend)")
            
            with MongoClient(AGENTS_MONGO_URI, serverSelectionTimeoutMS=5000) as client:
                db = client[db_name]
                collection = db[AGENTS_COLLECTION_NAME]
                
                try:
                    total_count = collection.count_documents({})
                    logger.info(f"[CONFIG LOAD] Total agents in collection: {total_count}")
                    
                    all_agents = list(collection.find({}, {"agentId": 1, "name": 1}).limit(10))
                    if all_agents:
                        logger.info(f"[CONFIG LOAD] Sample agents found:")
                        for agent in all_agents[:5]:
                            agent_id_sample = agent.get('agentId')
                            agent_name = agent.get('name', 'N/A')
                            agent_id_type = type(agent_id_sample).__name__
                            logger.info(f"[CONFIG LOAD]   - agentId: {agent_id_sample} (type: {agent_id_type}), name: {agent_name}")
                    else:
                        logger.warning(f"[CONFIG LOAD] No agents found in collection {db_name}.{AGENTS_COLLECTION_NAME}")
                        logger.warning(f"[CONFIG LOAD] This means either:")
                        logger.warning(f"[CONFIG LOAD]   1. Database/collection name mismatch with acmevoice_generic_backend")
                        logger.warning(f"[CONFIG LOAD]   2. Agents collection is empty")
                        logger.warning(f"[CONFIG LOAD]   3. Wrong database connection")
                except Exception as e:
                    logger.error(f"[CONFIG LOAD] Error accessing collection: {e}")
                
                agent_doc = None
                search_attempts = [
                    ("string", agent_id),
                    ("string (explicit)", str(agent_id)),
                ]
                
                if agent_id.isdigit():
                    search_attempts.append(("integer", int(agent_id)))
                
                for attempt_type, search_value in search_attempts:
                    agent_doc = collection.find_one({"agentId": search_value})
                    if agent_doc:
                        logger.info(f"[CONFIG LOAD] Found agent using {attempt_type} search: {search_value}")
                        break
                    else:
                        logger.debug(f"[CONFIG LOAD] Not found with {attempt_type} search: {search_value}")
                
                if agent_doc:
                    config_doc = {
                        "voice": agent_doc.get("voice", "en-IN-Chirp3-HD-Sulafat"),
                        "language": agent_doc.get("language", "en-IN"),
                        "speed": agent_doc.get("speed", 1.0),
                        "temperature": agent_doc.get("temperature", 0.0),
                        "greeting": agent_doc.get("greeting", ""),
                        "prompt": agent_doc.get("basePrompt", ""),
                        "guardrails": agent_doc.get("guardrails", ""),
                        "companyName": agent_doc.get("companyName", ""),
                        "companyProfile": agent_doc.get("companyProfile", "")
                    }
                    
                    logger.info(f"Configuration loaded from agents collection for agentId: {agent_id}")
                    logger.info(f"Loaded fields: {list(config_doc.keys())}")
                    
                    prompt_preview = config_doc.get("prompt", "")[:200] if config_doc.get("prompt") else "NO PROMPT FOUND"
                    logger.info(f"Prompt preview (first 200 chars): {prompt_preview}...")
                    
                    if config_doc.get("guardrails"):
                        logger.info(f"Guardrails loaded: {len(config_doc.get('guardrails', ''))} characters")
                    
                    return config_doc
                else:
                    error_msg = f"Agent configuration not found for agentId: {agent_id} in database {db_name}, collection {AGENTS_COLLECTION_NAME}"
                    logger.error("=" * 80)
                    logger.error("AGENT CONFIGURATION ERROR")
                    logger.error("=" * 80)
                    logger.error(f"Agent ID: {agent_id}")
                    logger.error(f"Database: {db_name}")
                    logger.error(f"Collection: {AGENTS_COLLECTION_NAME}")
                    logger.error(f"Total agents in collection: {total_count}")
                    logger.error("")
                    logger.error("Possible causes:")
                    logger.error("  1. Agent was never created via POST /api/agents")
                    logger.error("  2. Agent was deleted")
                    logger.error("  3. Database/collection mismatch between acmevoice_generic_backend and generic_acmevoice")
                    logger.error("  4. Wrong agentId being used")
                    logger.error("")
                    logger.error("Solutions:")
                    logger.error("  1. Create the agent via acmevoice_generic_backend API: POST /api/agents")
                    logger.error("  2. Verify the agentId matches the one returned from GET /api/agents")
                    logger.error("  3. Check that acmevoice_generic_backend MONGO_URI matches generic_acmevoice AGENTS_MONGO_URI")
                    logger.error("  4. Verify both services are using the same database name")
                    logger.error("=" * 80)
                    raise RuntimeError(error_msg)
        
        if agent_id is None:
            raise RuntimeError("agent_id is required. Please provide agentId when loading configuration.")
                
    except Exception as e:
        logger.error(f"Error loading config from MongoDB: {e}")
        raise

def save_config(config):  
    logger.warning("save_config() is deprecated. All config updates should go through acmevoice_generic_backend API.")
    raise RuntimeError("Direct config saves are disabled. Please use acmevoice_generic_backend API to update agent configurations.")

def _build_system_prompt(
    base_prompt: str,
    company_name: str = "",
    company_profile: str = "",
    guardrails: str = ""
) -> str:
    prompt_parts = []
    
    if company_name and company_name.strip():
        prompt_parts.append(f"You are an AI assistant representing {company_name.strip()}.")
        
        if company_profile and company_profile.strip():
            prompt_parts.append(f"About {company_name.strip()}: {company_profile.strip()}")
    
    if base_prompt and base_prompt.strip():
        if prompt_parts:
            prompt_parts.append(f"Your primary directive: {base_prompt.strip()}")
        else:
            prompt_parts.append(base_prompt.strip())
    
    if guardrails and guardrails.strip():
        prompt_parts.append(f"\n\nGuardrails:\n{guardrails.strip()}")
    
    final_prompt = "\n\n".join(prompt_parts) if prompt_parts else base_prompt or ""
    
    return final_prompt

def _build_greeting(greeting: str, company_name: str = "") -> str:
    if company_name and company_name.strip():
        if greeting and greeting.strip():
            return f"Hello! Welcome to {company_name.strip()}. {greeting.strip()}"
        else:
            return f"Hello! Welcome to {company_name.strip()}. How can I assist you today?"
    else:
        return greeting if greeting and greeting.strip() else "Hello! How can I assist you today?"
    
def _build_transcript_from_history(session) -> List[Dict[str, Any]]:
    try:
        hist = session.history.to_dict()
        items = hist.get("items", [])
    except Exception:
        items = []
    transcript = []
    turn = 1
    for it in items:
        role = it.get("role")
        content = it.get("content")
        if role in ("user", "assistant") and content:
            transcript.append({
                "id": it.get("id"),
                "role": role,
                "text": content,
                "turn": turn,
            })
            turn += 1
    return transcript

@fastapi_app.get("/config")
async def get_config(request: Request):  
    try:
        agent_id = request.query_params.get("agentId")
        
        if not agent_id:
            return JSONResponse(
                content={"error": "agentId query parameter is required"},
                status_code=400
            )
        
        config = load_config(agent_id=agent_id)
        logger.info(f"Configuration retrieved for agentId: {agent_id}")
        
        return JSONResponse(content=config)
    except Exception as e:
        logger.error(f"Error getting config from MongoDB: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)

@fastapi_app.post("/config")
async def update_config(request: Request):  
    try:
        agent_id = request.query_params.get("agentId")
        if not agent_id:
            return JSONResponse(
                content={"error": "agentId query parameter is required"},
                status_code=400
            )
        
        config_update = await request.json()
        
        backend_update = {}
        field_mapping = {
            "voice": "voice",
            "language": "language",
            "speed": "speed",
            "temperature": "temperature",
            "greeting": "greeting",
            "prompt": "basePrompt",
            "basePrompt": "basePrompt",
            "guardrails": "guardrails",
            "companyName": "companyName",
            "companyProfile": "companyProfile"
        }
        
        for key, value in config_update.items():
            backend_key = field_mapping.get(key)
            if backend_key:
                backend_update[backend_key] = value
            else:
                logger.warning(f"Ignoring unknown config field: {key}")
        
        backend_url = f"{ACMEVOICE_BACKEND_API_URL}/agents/{agent_id}"
        
        async with aiohttp.ClientSession() as session:
            async with session.put(
                backend_url,
                json=backend_update,
                headers={"Content-Type": "application/json"},
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                if response.status == 200:
                    updated_config = await response.json()
                    logger.info(f"Configuration updated via acmevoice_generic_backend for agentId: {agent_id}")
                    
                    mapped_response = {
                        "status": "updated",
                        "message": "Configuration saved successfully via acmevoice_generic_backend",
                        "agentId": agent_id,
                        "updated_fields": list(backend_update.keys()),
                        "config": {
                            "voice": updated_config.get("voice"),
                            "language": updated_config.get("language"),
                            "speed": updated_config.get("speed"),
                            "temperature": updated_config.get("temperature"),
                            "greeting": updated_config.get("greeting"),
                            "prompt": updated_config.get("basePrompt"),
                            "guardrails": updated_config.get("guardrails"),
                            "companyName": updated_config.get("companyName"),
                            "companyProfile": updated_config.get("companyProfile")
                        }
                    }
                    
                    return JSONResponse(content=mapped_response)
                else:
                    error_text = await response.text()
                    logger.error(f"Error updating config in acmevoice_generic_backend: {response.status} - {error_text}")
                    return JSONResponse(
                        content={"error": f"Failed to update config: {error_text}"},
                        status_code=response.status
                    )
    
    except aiohttp.ClientError as e:
        logger.error(f"Network error connecting to acmevoice_generic_backend: {e}")
        return JSONResponse(
            content={"error": f"Failed to connect to acmevoice_generic_backend: {str(e)}"},
            status_code=503
        )
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)

@fastapi_app.get("/getToken")
async def get_token(
    identity: Optional[str] = None,
    name: Optional[str] = None,
    room: Optional[str] = None,
    agentId: Optional[str] = None
):
    try:
        if identity is None:
            identity = f"user-{uuid.uuid4()}"
        
        if name is None:
            name = "User"
        
        if room is None:
            room_name = f"room-{uuid.uuid4().hex[:8]}"
        else:
            room_name = room

        if agentId:
            room_name = f"room-{agentId}-{uuid.uuid4().hex[:8]}"
            logger.info(f"Token generated with agentId: {agentId} for room: {room_name}")

        token = api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET) \
            .with_identity(identity) \
            .with_name(name) \
            .with_grants(api.VideoGrants(
                room_join=True,
                room=room_name,
                can_publish=True,
                can_subscribe=True,
                can_publish_data=True
            ))
        
        jwt = token.to_jwt()

        logger.info(f"Token generated for identity={identity}, room={room_name}")
        
        return JSONResponse(content={
            "room": room_name,
            "token": jwt
        })
    
    except Exception as e:
        logger.error(f"Error generating token: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)

class Language(Enum):
    ENGLISH = "english"
    ARABIC = "arabic"
    JAPANESE = "japanese"

@dataclass
class Note:
    id: str
    content: str
    timestamp: str

@dataclass
class UserData:
    ctx: JobContext
    notes: List[Note] = field(default_factory=list)
    user_name: Optional[str] = None
    language_preference: Language = Language.ENGLISH
    language_switch_lock: bool = False
    participant: Dict[str, Any] = field(default_factory=dict)
    participant_id: Optional[str] = None
    started_at_dt: Optional[datetime] = None

QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "documents")

_qdrant_client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
)

openai_client.api_key = os.getenv("OPENAI_API_KEY")

def _get_query_embedding(text: str) -> List[float]:
    try:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY not set - cannot generate embeddings")
        
        result = genai.embed_content(
            model="models/text-embedding-004",
            content=text,
            task_type="retrieval_query"
        )
        
        embedding = result['embedding']
        
        logger.debug(f"[Embedding] Generated 768D embedding for query: {text[:50]}...")
        return embedding
        
    except Exception as e:
        logger.error(f"[Embedding] Error generating Gemini embedding: {e}")
        raise RuntimeError(f"Failed to generate embedding: {e}")

def _create_kb_search_tool(agent_id: Optional[str] = None):
    @function_tool()
    async def search_knowledge_base(query: str) -> str:
        return await _search_knowledge_base(query, agent_id=agent_id)
    
    return search_knowledge_base

async def _search_knowledge_base(query: str, agent_id: Optional[str] = None) -> str:
    try:
        logger.info(f"[Qdrant KB] Searching knowledge base for query: {query}, agentId: {agent_id}")
        
        filter_conditions = []
        if agent_id:
            filter_conditions.append(
                FieldCondition(key="agentId", match=MatchValue(value=agent_id))
            )
        else:
            logger.warning("[Qdrant KB] No agentId provided - searching all documents (not recommended)")
        
        query_vec = await asyncio.to_thread(_get_query_embedding, query)

        search_kwargs = {
            "collection_name": QDRANT_COLLECTION,
            "query_vector": query_vec,
            "limit": 3,
            "search_params": SearchParams(
                hnsw_ef=128,
                exact=False
            ),
        }
        
        if agent_id and filter_conditions:
            search_kwargs["query_filter"] = Filter(must=filter_conditions)
            logger.info(f"[Qdrant KB] Filtering by agentId: {agent_id}")

        results = await asyncio.to_thread(
            _qdrant_client.search,
            **search_kwargs
        )

        if not results:
            logger.info(f"[Qdrant KB] No relevant results found (agentId: {agent_id or 'all'})")
            return "No relevant information found in the knowledge base."

        snippets = []
        for r in results:
            payload = r.payload or {}
            title = payload.get("title", "").strip()
            description = payload.get("description", "").strip()
            
            if title and description:
                txt = f"{title}\n\n{description}"
            elif title:
                txt = title
            elif description:
                txt = description
            else:
                continue
            
            snippets.append(txt.strip())
        
        if not snippets:
            return "No relevant information found in the knowledge base."

        combined = "\n---\n".join(snippets)
        logger.info(f"[Qdrant KB] Found {len(snippets)} semantic matches (agentId: {agent_id or 'all'})")
        
        return f"{combined[:1200]}"
    
    except Exception as e:
        logger.error(f"[Qdrant KB] Error retrieving information: {e}")
        return f"Error retrieving information: {e}"


async def should_use_knowledge_base(query: str) -> bool:
    try:
        logger.info(f"[KB Classifier] Analyzing query: '{query}'")
        
        response = await asyncio.to_thread(
            openai_client.chat.completions.create,
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": """You are a query classifier for an AI assistant with access to a knowledge base.

Your job: Determine if the user's query requires searching the knowledge base for stored information.

**Search KB (Reply "YES") when query:**
- Asks about specific information, facts, or details
- Requests information that might be in stored documents
- Needs factual, domain-specific, or stored knowledge
- Asks about something that might be documented
- Requires specific data, policies, procedures, or information
- Needs details about products, services, or entities
- Asks "what", "how", "where", "when", "who" questions about specific topics

**Don't search KB (Reply "NO") when query:**
- Is a greeting (Hello, Hi, Good morning, Hey)
- Is a thanks/acknowledgment (Thank you, Thanks, Okay, Sure)
- Is a clarification request (Can you repeat? What did you say?)
- Is casual chat (How are you? Nice talking to you)
- Is a language switching request
- Is a very short response (Yes, No, Hmm, OK)
- Is a simple confirmation or agreement
- Can be answered with general knowledge or conversation

**IMPORTANT:** 
- Reply ONLY with "YES" or "NO" (nothing else)
- Works for all languages (English, Arabic, Japanese, etc.)
- When uncertain, prefer "YES" (better to search than miss info)
- Focus on whether the query needs specific stored information vs general conversation

Examples:
"What are your services?" → YES
"Tell me about your products" → YES
"What is the price?" → YES
"What are your policies?" → YES
"Hello, how are you?" → NO
"Thank you so much" → NO
"Can you repeat that?" → NO
"Yes, that's correct" → NO
"Okay" → NO"""
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            temperature=0.1,
            max_tokens=5,
            timeout=5.0
        )
        
        answer = response.choices[0].message.content.strip().upper()
        needs_kb = (answer == "YES")
        
        if needs_kb:
            logger.info(f"[KB Classifier] MIGHT NEED KB - LLM will decide via function tool")
        else:
            logger.info(f"[KB Classifier] OBVIOUS NON-KB - Skipping KB search (greeting/acknowledgment)")
        
        return needs_kb
        
    except asyncio.TimeoutError:
        logger.warning(f"[KB Classifier] TIMEOUT - Defaulting to let LLM decide")
        return True
        
    except Exception as e:
        logger.warning(f"[KB Classifier] ERROR: {e} - Defaulting to let LLM decide")
        return True


class AcmevoiceAgent(Agent):
    
    def __init__(self, config=None, agent_id: Optional[str] = None) -> None:
        if config is None:
            config = load_config(agent_id=agent_id)
        
        base_prompt = config.get("prompt", "")
        guardrails = config.get("guardrails", "")
        company_name = config.get("companyName", "")
        company_profile = config.get("companyProfile", "")
        
        configured_voice = config.get("voice")
        configured_language = config.get("language")
        configured_speed = config.get("speed", 1.0)
        
        instructions = _build_system_prompt(
            base_prompt=base_prompt,
            company_name=company_name,
            company_profile=company_profile,
            guardrails=guardrails
        )
        
        if instructions:
            prompt_preview = instructions[:200] if len(instructions) > 200 else instructions
            logger.info(f"[AcmevoiceAgent.__init__] Using prompt (preview): {prompt_preview}...")
            if company_name:
                logger.info(f"[AcmevoiceAgent.__init__] Company context included: {company_name}")
        else:
            logger.warning("[AcmevoiceAgent.__init__] WARNING: No prompt found in config!")
        
        logger.info(f"[AcmevoiceAgent.__init__] TTS Configuration:")
        logger.info(f"  - Voice: {configured_voice}")
        logger.info(f"  - Language: {configured_language}")
        logger.info(f"  - Speed: {configured_speed}")
        
        instructions += "\n\nYou have access to a knowledge base search tool (search_knowledge_base). Use this tool whenever you need to find specific information, facts, or details from stored documents or knowledge that would help answer the user's question. The tool searches through available documents using semantic search to find the most relevant information. Use it proactively when users ask questions that might be answered by information in the knowledge base."
        
        logger.info("Initializing AcmevoiceAgent with HYBRID KB (Realtime API + Tool-based KB Search)")
        
        kb_tool = _create_kb_search_tool(agent_id)
        
        self._kb_tool = kb_tool
        self._agent_id = agent_id
        
        super().__init__(
            instructions=instructions,
            
            llm=openai.realtime.RealtimeModel(
                modalities=["text", "audio"],
                temperature=config.get("temperature"),
                turn_detection={
                    "type": "server_vad",
                    "threshold": 0.5,
                    "prefix_padding_ms": 300,
                    "silence_duration_ms": 500,
                },
            ),
            
            tts=google.TTS(
                voice_name=configured_voice or "en-IN-Chirp3-HD-Sulafat",
                language=configured_language or "en-IN",
                speaking_rate=configured_speed,
            ),
            
            vad=silero.VAD.load(
                activation_threshold=1.2,
                min_silence_duration=1.1
            ),
        )
        
        logger.info("Knowledge base search tool created - will be registered when session starts")

    async def _set_language_directive(self, lang_pref: Language):
        try:
            chat_ctx = self.chat_ctx.copy()
            
            chat_ctx.items = [i for i in chat_ctx.items if not (i.role == "system" and "respond in" in i.content.lower())]
            
            if lang_pref == Language.ARABIC:
                chat_ctx.add_message(role="system", content="You should now respond in Arabic.")
                self.tts.voice_name = "ar-XA-Chirp3-HD-Achernar"
                self.tts.language = "ar-XA"
                logger.info("Language switched to Arabic")
            
            elif lang_pref == Language.JAPANESE:
                chat_ctx.add_message(role="system", content="You should now respond in Japanese.")
                self.tts.voice_name = "ja-JP-Chirp3-HD-Achernar"
                self.tts.language = "ja-JP"
                logger.info("Language switched to Japanese")
            
            else:
                chat_ctx.add_message(role="system", content="You should now respond in English.")
                self.tts.voice_name = "en-IN-Chirp3-HD-Sulafat"
                self.tts.language = "en-IN"
                logger.info("Language switched to English")

            await self.update_chat_ctx(chat_ctx)
            
        except Exception as e:
            logger.error(f"Error setting language directive: {e}")
    
    async def on_enter(self) -> None:
        try:
            logger.info("Agent session started - on_enter() called")
            
            if hasattr(self, '_kb_tool') and self._kb_tool:
                try:
                    chat_ctx = self.chat_ctx.copy()
                    
                    if hasattr(chat_ctx, 'register_tool'):
                        chat_ctx.register_tool(self._kb_tool)
                        await self.update_chat_ctx(chat_ctx)
                        logger.info("KB search tool registered via chat context")
                    elif hasattr(self, 'register_tool'):
                        self.register_tool(self._kb_tool)
                        logger.info("KB search tool registered via agent")
                    else:
                        logger.info("KB search tool is available - OpenAI Realtime may auto-detect function_tool decorated functions")
                        logger.info("Tool will be called automatically when LLM decides it's needed")
                except Exception as e:
                    logger.error(f"Error registering KB tool: {e}")
                    logger.info("Continuing without explicit tool registration - tool may still work via function_tool decorator")
            
            chat_ctx = self.chat_ctx.copy()
            
            agent_id = None
            if hasattr(self.session, 'userdata') and self.session.userdata:
                agent_id = getattr(self.session.userdata, "agentId", None)
            
            config = load_config(agent_id=agent_id)
            
            base_prompt = config.get("prompt", "")
            guardrails = config.get("guardrails", "")
            company_name = config.get("companyName", "")
            company_profile = config.get("companyProfile", "")
            
            full_prompt = _build_system_prompt(
                base_prompt=base_prompt,
                company_name=company_name,
                company_profile=company_profile,
                guardrails=guardrails
            )
            
            if full_prompt:
                prompt_preview = full_prompt[:200] if len(full_prompt) > 200 else full_prompt
                logger.info(f"[on_enter] Using prompt from config (preview): {prompt_preview}...")
                if company_name:
                    logger.info(f"[on_enter] Company context included: {company_name}")
            else:
                logger.error("[on_enter] ERROR: No prompt found in config!")
            
            configured_voice = config.get("voice")
            configured_language = config.get("language")
            configured_speed = config.get("speed", 1.0)
            
            if configured_voice:
                self.tts.voice_name = configured_voice
                logger.info(f"[on_enter] TTS voice updated to: {configured_voice}")
            else:
                logger.warning(f"[on_enter] No voice in config, using default: {self.tts.voice_name}")
            
            if configured_language:
                self.tts.language = configured_language
                logger.info(f"[on_enter] TTS language updated to: {configured_language}")
            else:
                logger.warning(f"[on_enter] No language in config, using default: {self.tts.language}")
            
            if configured_speed:
                self.tts.speaking_rate = configured_speed
                logger.info(f"[on_enter] TTS speed updated to: {configured_speed}")
            
            chat_ctx.items = [i for i in chat_ctx.items if i.role != "system"]
            
            chat_ctx.add_message(role="system", content=full_prompt)
            await self.update_chat_ctx(chat_ctx)
            logger.info("System prompt from agent configuration added to chat context")

            ud = self.session.userdata
            
            if configured_language and configured_language.startswith("ar"):
                ud.language_preference = Language.ARABIC
                logger.info(f"[on_enter] Initial language preference set to ARABIC (from config: {configured_language})")
                logger.info(f"[on_enter] TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
            elif configured_language and configured_language.startswith("ja"):
                ud.language_preference = Language.JAPANESE
                logger.info(f"[on_enter] Initial language preference set to JAPANESE (from config: {configured_language})")
                logger.info(f"[on_enter] TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
            elif configured_language and configured_language.startswith("en"):
                ud.language_preference = Language.ENGLISH
                logger.info(f"[on_enter] Initial language preference set to ENGLISH (from config: {configured_language})")
                logger.info(f"[on_enter] TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
            else:
                ud.language_preference = Language.ENGLISH
                logger.warning(f"[on_enter] Unknown language in config: {configured_language}, defaulting to ENGLISH")
                logger.warning(f"[on_enter] TTS settings: voice={self.tts.voice_name}, language={self.tts.language}")

            base_greeting = config.get("greeting", "")
            greet = _build_greeting(greeting=base_greeting, company_name=company_name)
            
            await self.session.say(greet, allow_interruptions=True)
            logger.info(f"Greeting sent: {greet}")
            if company_name:
                logger.info(f"[on_enter] Greeting includes company name: {company_name}")
            
            chat_ctx.add_message(role="assistant", content=greet)
            await self.update_chat_ctx(chat_ctx)

            pid = getattr(self.session.userdata, "participant_id", None)
            logger.info(f"[GREETING] participant_id={pid}, language_preference={ud.language_preference.value}")

            
        except Exception as e:
            logger.error(f"Error in on_enter: {e}", exc_info=True)

    async def on_transcript(self, segment) -> None:
        try:
            ud = self.session.userdata
            
            if ud.language_switch_lock:
                await super().on_transcript(segment)
                return
            
            lang_code = (segment.language or "").lower()
            transcript_text = segment.text.strip()
            
            logger.info(f"[Transcript] User said: '{transcript_text}' | Language: {lang_code}")

            word_count = len(transcript_text.split())
            
            if word_count >= 3:
                needs_kb = await should_use_knowledge_base(transcript_text)
                
                if not needs_kb:
                    logger.info(f"[KB Pipeline] FAST-PATH: Classifier suggests non-KB query (greeting/acknowledgment)")
                    logger.info(f"[KB Pipeline] LLM still has KB tool available - will decide based on context")
                else:
                    logger.info(f"[KB Pipeline] NORMAL-PATH: Query might need KB - LLM will decide via function tool")
            else:
                logger.info(f"[KB Pipeline] FAST-PATH: Short query ({word_count} words) - skipping classifier")

            if lang_code.startswith("ar") and ud.language_preference != Language.ARABIC:
                if any('\u0600' <= char <= '\u06FF' for char in transcript_text):
                    logger.info("[Language] Switching to ARABIC")
                    
                    ud.language_switch_lock = True
                    ud.language_preference = Language.ARABIC
                    await self._set_language_directive(Language.ARABIC)
                    await self.session.say("حسنًا، الآن سنتحدث باللغة العربية.", allow_interruptions=True)
                    await asyncio.sleep(1)
                    ud.language_switch_lock = False

            elif lang_code.startswith("ja") and ud.language_preference != Language.JAPANESE:
                if any('\u3040' <= char <= '\u309F' or '\u30A0' <= char <= '\u30FF' or '\u4E00' <= char <= '\u9FAF' for char in transcript_text):
                    logger.info("[Language] Switching to JAPANESE")
                    
                    ud.language_switch_lock = True
                    ud.language_preference = Language.JAPANESE
                    await self._set_language_directive(Language.JAPANESE)
                    await self.session.say("わかりました。日本語で続けます。", allow_interruptions=True)
                    await asyncio.sleep(1)
                    ud.language_switch_lock = False

            elif lang_code.startswith("en") and ud.language_preference != Language.ENGLISH:
                logger.info("[Language] Switching to ENGLISH")
                
                ud.language_switch_lock = True
                ud.language_preference = Language.ENGLISH
                await self._set_language_directive(Language.ENGLISH)
                await self.session.say("Sure, I'll continue in English.", allow_interruptions=True)
                await asyncio.sleep(1)
                ud.language_switch_lock = False

            await super().on_transcript(segment)
            
        except Exception as e:
            logger.error(f"[Transcript] ERROR in on_transcript: {e}", exc_info=True)
            await super().on_transcript(segment)

def _participant_snapshot(p) -> Dict[str, Any]:
    attrs = {}
    try:
        attrs = dict(getattr(p, "attributes", {}) or {})
    except Exception:
        attrs = {}
    return {
        "participant_id": str(uuid.uuid4()),
        "identity": getattr(p, "identity", None),
        "metadata": getattr(p, "metadata", None),
        "attributes": attrs,
        "joined_at": _now_iso_utc(),
    }

def save_session_to_mongo(session, room_name: str) -> Optional[str]:
    try:
        with MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000) as client:
            db = client[DB_NAME]
            collection = db[MONGO_COLLECTION]

            started_iso = (session.userdata.started_at_dt.isoformat(timespec="seconds").replace("+00:00", "Z")
                           if session.userdata.started_at_dt else _now_iso_utc())
            ended_iso = _now_iso_utc()

            try:
                duration_seconds = int(
                    (datetime.fromisoformat(ended_iso.replace("Z","+00:00")) -
                     datetime.fromisoformat(started_iso.replace("Z","+00:00"))).total_seconds()
                )
            except Exception:
                duration_seconds = 0

            participant = session.userdata.participant or {}
            participant_id = session.userdata.participant_id or participant.get("participant_id") or str(uuid.uuid4())

            doc = {
                "session_id": str(uuid.uuid4()),
                "room": {"name": room_name},
                "agent_identity": os.getenv("AGENT_IDENTITY"),

                "participant": {
                    "participant_id": participant_id,
                    "identity": participant.get("identity"),
                    "metadata": participant.get("metadata"),
                    "attributes": participant.get("attributes"),
                    "joined_at": participant.get("joined_at"),
                },

                "language_preference": (
                    session.userdata.language_preference.value
                    if getattr(session.userdata, "language_preference", None) else None
                ),

                "transcript": _build_transcript_from_history(session),

                "started_at": started_iso,
                "ended_at": ended_iso,
                "duration": {"seconds": duration_seconds, "hms": _hms(duration_seconds)},
            }

            res = collection.insert_one(doc)
            logger.info(f"[Mongo] Session data successfully saved to MongoDB!")
            logger.info(f"[Mongo] Database: {DB_NAME}, Collection: {MONGO_COLLECTION}")
            logger.info(f"[Mongo] Document ID: {res.inserted_id}")
            logger.info(f"[Mongo] Participant ID: {participant_id}, Room: {room_name}")
            return str(res.inserted_id)
    except Exception as e:
        logger.error(f"[Mongo] Failed to save session: {e}")
        return None


async def entrypoint(ctx: JobContext):
    try:
        logger.info("Connecting to room...")
        await ctx.connect()
        logger.info("Connected to room successfully")

        participant = await ctx.wait_for_participant()
        snap = _participant_snapshot(participant)
        participant_id = snap["participant_id"]
        logger.info(f"[PARTICIPANT:init] identity={snap.get('identity')} | assigned_id={participant_id}")

        background_audio = BackgroundAudioPlayer(
            ambient_sound=AudioConfig(BuiltinAudioClip.OFFICE_AMBIENCE, volume=1.5),
            thinking_sound=[
                AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=0.8),
                AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=0.7),
            ],
        )
        
        session = AgentSession(
            userdata=UserData(ctx=ctx),
            preemptive_generation=True,
        )
        session.userdata.participant = snap
        session.userdata.participant_id = participant_id
        session.userdata.user_name = participant_id
        session.userdata.started_at_dt = datetime.now(timezone.utc)

        logger.info("Starting agent session...")
        
        agent_id = None
        
        if ctx.room and hasattr(ctx.room, 'name') and ctx.room.name:
            room_name = ctx.room.name
            logger.info(f"Attempting to extract agentId from room name: {room_name}")
            if room_name.startswith("room-"):
                remaining = room_name[5:]
                last_hyphen_idx = remaining.rfind("-")
                if last_hyphen_idx > 0:
                    potential_agent_id = remaining[:last_hyphen_idx]
                    random_suffix = remaining[last_hyphen_idx + 1:]
                    if len(random_suffix) == 8 and all(c in '0123456789abcdef' for c in random_suffix.lower()):
                        agent_id = potential_agent_id
                        logger.info(f"Extracted agentId '{agent_id}' from room name: {room_name}")
        
        if not agent_id and ctx.room and hasattr(ctx.room, 'metadata') and ctx.room.metadata:
            try:
                import json
                metadata = json.loads(ctx.room.metadata) if isinstance(ctx.room.metadata, str) else ctx.room.metadata
                if isinstance(metadata, dict):
                    agent_id = metadata.get("agentId")
                if agent_id:
                    logger.info(f"Extracted agentId from room metadata: {agent_id}")
            except Exception as e:
                logger.debug(f"Could not parse room metadata: {e}")
        
        if not agent_id:
            agent_id = os.getenv("AGENT_ID")
            if agent_id:
                logger.info(f"Using agentId from environment variable: {agent_id}")
        
        if agent_id:
            session.userdata.agentId = agent_id
            logger.info(f"Using agent configuration for agentId: {agent_id}")
        else:
            error_msg = "agentId is required but not found. Please ensure agentId is passed in the room name or metadata."
            logger.error(error_msg)
            raise RuntimeError(error_msg)
        
        logger.info(f"[ENTRYPOINT] Loading configuration for agentId: {agent_id}")
        current_config = load_config(agent_id=agent_id)
        
        logger.info(f"[ENTRYPOINT] Configuration loaded successfully:")
        logger.info(f"  - Language: {current_config.get('language', 'N/A')}")
        logger.info(f"  - Voice: {current_config.get('voice', 'N/A')}")
        logger.info(f"  - Speed: {current_config.get('speed', 'N/A')}")
        logger.info(f"  - Temperature: {current_config.get('temperature', 'N/A')}")
        logger.info(f"  - Has prompt: {'Yes' if current_config.get('prompt') else 'No'}")
        logger.info(f"  - Has greeting: {'Yes' if current_config.get('greeting') else 'No'}")

        
        await session.start(
            agent=AcmevoiceAgent(config=current_config, agent_id=agent_id),
            room=ctx.room,
            room_input_options=RoomInputOptions(
                noise_cancellation=noise_cancellation.BVCTelephony(),
            ),
        )
        
        try:
            await background_audio.start(room=ctx.room, agent_session=session)
            logger.info("Background audio started")
        except Exception as e:
            logger.warning(f"Failed to start background audio: {e}")
        
        try:
            while ctx.room is not None and not getattr(ctx.room, "is_closed", False):
                await asyncio.sleep(1)
        finally:
            try:
                logger.info("[Mongo] Attempting to save session data...")
                room_name = ctx.room.name if ctx.room else "unknown-room"
                await asyncio.to_thread(save_session_to_mongo, session, room_name)
            except Exception as e:
                logger.error(f"[Mongo] Failed to save session: {e}", exc_info=True)
            try:
                await background_audio.aclose()
                logger.info("Background audio stopped")
            except Exception as e:
                logger.warning(f"Error stopping background audio: {e}")
            try:
                await session.aclose()
            except Exception:
                pass
                
    except Exception as e:
        logger.error(f"Error in entrypoint: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    import threading
    import uvicorn

    def run_fastapi():
        uvicorn.run(
            fastapi_app,
            host="0.0.0.0",
            port=int(os.getenv("PORT", 9000)),
            log_level="info"
        )

    threading.Thread(target=run_fastapi, daemon=True).start()
    logger.info("FastAPI server started on port 9000")
    logger.info("Available endpoints: /getToken, /config (GET/POST)")

    room_name = os.getenv("ROOM_NAME", "realestate-room")
    agent_identity = os.getenv("AGENT_IDENTITY", f"real-estate-collect-{uuid.uuid4().hex[:8]}")

    logger.info(f"Starting agent with room={room_name}, identity={agent_identity}")

    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
        )
    )