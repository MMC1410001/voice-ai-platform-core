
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
# from livekit.plugins import google, silero, azure, deepgram
# from livekit.plugins import openai, noise_cancellation  
# from livekit import api  

# from fastapi import FastAPI, Request, Response
# from fastapi.responses import JSONResponse
# from fastapi.middleware.cors import CORSMiddleware

# import openai as openai_client
# import google.generativeai as genai

# from qdrant_client import QdrantClient
# from qdrant_client.models import Filter, FieldCondition, MatchText, MatchValue, SearchParams

# def _now_iso_utc() -> str:
#     return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

# def _hms(total_seconds: int) -> str:
#     h, rem = divmod(total_seconds, 3600)
#     m, s = divmod(rem, 60)
#     return f"{h:02d}:{m:02d}:{s:02d}"

# fastapi_app = FastAPI()

# fastapi_app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
# logger = logging.getLogger("acmevoice-agent1")
# logger.setLevel(logging.INFO)

# load_dotenv()
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key.json"

# LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
# LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# if GEMINI_API_KEY:
#     genai.configure(api_key=GEMINI_API_KEY)
#     logger.info("Gemini API configured for embeddings")
# else:
#     logger.warning("GEMINI_API_KEY not set - KB embeddings will fail!")

# if not LIVEKIT_API_KEY or not LIVEKIT_API_SECRET:
#     raise RuntimeError("LIVEKIT_API_KEY and LIVEKIT_API_SECRET must be set as environment variables.")

# # Deepgram configuration
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

# if not DEEPGRAM_API_KEY:
#     logger.warning("DEEPGRAM_API_KEY not set - Multi-language STT will not work!")
# else:
#     logger.info("Azure STT and Deepgram STT configured")

# DB_USERNAME = os.getenv("DB_USERNAME", "admin")
# DB_PASSWORD = os.getenv("DB_PASSWORD", "AcmeaiPharma@123")
# DB_HOST = os.getenv("DB_HOST", "203.0.113.10")
# DB_PORT = os.getenv("DB_PORT", "27017")
# DB_NAME = os.getenv("DB_NAME", "acmevoice_db")
# AGENTS_DB_NAME = os.getenv("AGENTS_DB_NAME", os.getenv("DB_NAME", "acmevoice_db"))
# MONGO_AUTHDB = os.getenv("MONGO_AUTHDB", "admin")
# MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "acmevoice_agent_sessions")

# MONGODB_URI = os.getenv("MONGODB_URI")
# if MONGODB_URI:
#     if '@' in MONGODB_URI:
#         parts_after_at = MONGODB_URI.split('@', 1)[1]
#         if '/' in parts_after_at:
#             host_and_rest = parts_after_at.split('/', 1)
#             if len(host_and_rest) == 2:
#                 host_port = host_and_rest[0]
#                 db_and_query = host_and_rest[1]
#                 if db_and_query.startswith('?'):
#                     query_part = db_and_query
#                     credentials_part = MONGODB_URI.split('@')[0]
#                     MONGO_URI = f"{credentials_part}@{host_port}/{DB_NAME}{query_part}"
#                 else:
#                     db_part = db_and_query.split('?')[0]
#                     if db_part:
#                         DB_NAME = db_part
#                     MONGO_URI = MONGODB_URI
#         else:
#             credentials_part = MONGODB_URI.split('@')[0]
#             MONGO_URI = f"{credentials_part}@{parts_after_at}/{DB_NAME}?authSource={MONGO_AUTHDB}"
#     else:
#         _u = urllib.parse.quote_plus(DB_USERNAME)
#         _p = urllib.parse.quote_plus(DB_PASSWORD)
#         MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{DB_NAME}?authSource={MONGO_AUTHDB}"

# else:
#     _u = urllib.parse.quote_plus(DB_USERNAME)
#     _p = urllib.parse.quote_plus(DB_PASSWORD)
#     MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{DB_NAME}?authSource={MONGO_AUTHDB}"

# if not os.getenv("AGENTS_DB_NAME"):
#     AGENTS_DB_NAME = DB_NAME

# if '@' in MONGO_URI and '/' in MONGO_URI.split('@')[1]:
#     uri_parts = MONGO_URI.split('@')
#     if len(uri_parts) == 2:
#         credentials = uri_parts[0]
#         host_and_rest = uri_parts[1]
#         host_db_split = host_and_rest.split('/', 1)
#         if len(host_db_split) == 2:
#             host_port = host_db_split[0]
#             db_and_query = host_db_split[1]
#             if '?' in db_and_query:
#                 query_part = '?' + db_and_query.split('?', 1)[1]
#             else:
#                 query_part = f"?authSource={MONGO_AUTHDB}"
#             AGENTS_MONGO_URI = f"{credentials}@{host_port}/{AGENTS_DB_NAME}{query_part}"
#         else:
#             _u = urllib.parse.quote_plus(DB_USERNAME)
#             _p = urllib.parse.quote_plus(DB_PASSWORD)
#             AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"
#     else:
#         _u = urllib.parse.quote_plus(DB_USERNAME)
#         _p = urllib.parse.quote_plus(DB_PASSWORD)
#         AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"
# else:
#     _u = urllib.parse.quote_plus(DB_USERNAME)
#     _p = urllib.parse.quote_plus(DB_PASSWORD)
#     AGENTS_MONGO_URI = f"mongodb://{_u}:{_p}@{DB_HOST}:{DB_PORT}/{AGENTS_DB_NAME}?authSource={MONGO_AUTHDB}"

# AGENTS_COLLECTION_NAME = "agents"

# logger.info(f"[CONFIG] MongoDB URI: {MONGO_URI.split('@')[0]}@*** (database: {DB_NAME})")
# logger.info(f"[CONFIG] Agents MongoDB URI: {AGENTS_MONGO_URI.split('@')[0]}@*** (database: {AGENTS_DB_NAME}, collection: {AGENTS_COLLECTION_NAME})")

# ACMEVOICE_BACKEND_API_URL = os.getenv("ACMEVOICE_BACKEND_API_URL", "https://api.example.com/api")

# def load_config(agent_id: Optional[str] = None, is_viewer: bool = False):  
#     """
#     Load agent configuration from database.
#     For viewers (is_viewer=True), company context is not loaded (context isolation).
#     """
#     try:
#         if agent_id:
#             db_name = AGENTS_DB_NAME
#             if not db_name:
#                 uri_parts = AGENTS_MONGO_URI.split('/')
#                 if len(uri_parts) > 3:
#                     db_part = uri_parts[-1].split('?')[0]
#                     if db_part:
#                         db_name = db_part
#                 if not db_name:
#                     db_name = "acmevoice_db"
            
#             logger.info(f"[CONFIG LOAD] Attempting to load agent configuration")
#             logger.info(f"[CONFIG LOAD] agentId: {agent_id}, is_viewer: {is_viewer}")
#             uri_for_log = AGENTS_MONGO_URI
#             if '@' in uri_for_log:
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
                
#                 try:
#                     total_count = collection.count_documents({})
#                     logger.info(f"[CONFIG LOAD] Total agents in collection: {total_count}")
                    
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
                
#                 agent_doc = None
#                 search_attempts = [
#                     ("string", agent_id),
#                     ("string (explicit)", str(agent_id)),
#                 ]
                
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
#                     # Context isolation: For viewers, don't load company data
#                     if is_viewer:
#                         logger.info(f"[CONFIG LOAD] VIEWER MODE: Excluding company context from config")
#                         # Get company name to remove it from basePrompt and greeting if embedded
#                         company_name_from_db = agent_doc.get("companyName", "")
#                         company_profile_from_db = agent_doc.get("companyProfile", "")
#                         base_prompt_raw = agent_doc.get("basePrompt", "")
#                         greeting_raw = agent_doc.get("greeting", "")
                        
#                         # Remove company name from basePrompt if it's embedded in the text
#                         base_prompt_clean = base_prompt_raw
#                         greeting_clean = greeting_raw
                        
#                         if company_name_from_db:
#                             import re
#                             # Remove company name from prompt (case-insensitive, word boundaries)
#                             company_name_escaped = re.escape(company_name_from_db)
#                             base_prompt_clean = re.sub(r'\b' + company_name_escaped + r'\b', '[Company Name]', base_prompt_clean, flags=re.IGNORECASE)
#                             greeting_clean = re.sub(r'\b' + company_name_escaped + r'\b', '[Company Name]', greeting_clean, flags=re.IGNORECASE)
#                             # Also try simple replace for partial matches
#                             base_prompt_clean = base_prompt_clean.replace(company_name_from_db, "[Company Name]")
#                             greeting_clean = greeting_clean.replace(company_name_from_db, "[Company Name]")
                        
#                         config_doc = {
#                             "voice": agent_doc.get("voice", "en-IN-Chirp3-HD-Sulafat"),
#                             "language": agent_doc.get("language", "en-IN"),
#                             "speed": agent_doc.get("speed", 1.0),
#                             "temperature": agent_doc.get("temperature", 0.0),
#                             "greeting": greeting_clean,  # Cleaned greeting without company name
#                             "prompt": base_prompt_clean,  # Cleaned prompt without company name
#                             "guardrails": agent_doc.get("guardrails", ""),
#                             "companyName": "",  # Context isolation: empty for viewers
#                             "companyProfile": ""  # Context isolation: empty for viewers
#                         }
#                         logger.info(f"[CONFIG LOAD] VIEWER MODE: Removed company name from prompt and greeting")
#                     else:
#                         config_doc = {
#                             "voice": agent_doc.get("voice", "en-IN-Chirp3-HD-Sulafat"),
#                             "language": agent_doc.get("language", "en-IN"),
#                             "speed": agent_doc.get("speed", 1.0),
#                             "temperature": agent_doc.get("temperature", 0.0),
#                             "greeting": agent_doc.get("greeting", ""),
#                             "prompt": agent_doc.get("basePrompt", ""),
#                             "guardrails": agent_doc.get("guardrails", ""),
#                             "companyName": agent_doc.get("companyName", ""),
#                             "companyProfile": agent_doc.get("companyProfile", "")
#                         }
                    
#                     logger.info(f"Configuration loaded from agents collection for agentId: {agent_id}")
#                     logger.info(f"Loaded fields: {list(config_doc.keys())}")
                    
#                     prompt_preview = config_doc.get("prompt", "")[:200] if config_doc.get("prompt") else "NO PROMPT FOUND"
#                     logger.info(f"Prompt preview (first 200 chars): {prompt_preview}...")
                    
#                     if config_doc.get("guardrails"):
#                         logger.info(f"Guardrails loaded: {len(config_doc.get('guardrails', ''))} characters")
                    
#                     return config_doc
#                 else:
#                     error_msg = f"Agent configuration not found for agentId: {agent_id} in database {db_name}, collection {AGENTS_COLLECTION_NAME}"
#                     logger.error("=" * 80)
#                     logger.error("AGENT CONFIGURATION ERROR")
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
        
#         if agent_id is None:
#             raise RuntimeError("agent_id is required. Please provide agentId when loading configuration.")
                
#     except Exception as e:
#         logger.error(f"Error loading config from MongoDB: {e}")
#         raise

# def save_config(config):  
#     logger.warning("save_config() is deprecated. All config updates should go through acmevoice_generic_backend API.")
#     raise RuntimeError("Direct config saves are disabled. Please use acmevoice_generic_backend API to update agent configurations.")

# def _build_system_prompt(
#     base_prompt: str,
#     company_name: str = "",
#     company_profile: str = "",
#     guardrails: str = ""
# ) -> str:
#     """
#     Build system prompt from components.
#     Note: For viewers, company_name and company_profile should be empty strings (context isolation).
#     """
#     prompt_parts = []
    
#     if company_name and company_name.strip():
#         prompt_parts.append(f"You are an AI assistant representing {company_name.strip()}.")
        
#         if company_profile and company_profile.strip():
#             prompt_parts.append(f"About {company_name.strip()}: {company_profile.strip()}")
    
#     if base_prompt and base_prompt.strip():
#         if prompt_parts:
#             prompt_parts.append(f"Your primary directive: {base_prompt.strip()}")
#         else:
#             prompt_parts.append(base_prompt.strip())
    
#     if guardrails and guardrails.strip():
#         prompt_parts.append(f"\n\nGuardrails:\n{guardrails.strip()}")
    
#     final_prompt = "\n\n".join(prompt_parts) if prompt_parts else base_prompt or ""
    
#     return final_prompt

# def _build_greeting(greeting: str, company_name: str = "") -> str:
#     """
#     Build greeting from components.
#     Note: For viewers, company_name should be empty string (context isolation).
#     """
#     if company_name and company_name.strip():
#         if greeting and greeting.strip():
#             return f"Hello! Welcome to {company_name.strip()}. {greeting.strip()}"
#         else:
#             return f"Hello! Welcome to {company_name.strip()}. How can I assist you today?"
#     else:
#         return greeting if greeting and greeting.strip() else "Hello! How can I assist you today?"
    
# def _get_stt_for_language(language_code: str):
#     """
#     Select appropriate STT provider based on language.
    
#     Args:
#         language_code: Language code (e.g., "ar-XA", "en-IN", "ja-JP", "hi-IN")
    
#     Returns:
#         STT instance (Google for Arabic, Deepgram for others)
#     """
#     try:
#         # Arabic uses Google STT
#         if language_code.startswith("ar"):
#             logger.info(f"[STT] Using Google STT for Arabic language: {language_code}")
#             return google.STT(
#                 language=language_code,  # e.g., "ar-XA" or "ar-SA"
#             )
        
#         # All other languages use Deepgram
#         else:
#             logger.info(f"[STT] Using Deepgram STT for language: {language_code}")
            
#             # Map language codes to Deepgram language strings
#             if language_code.startswith("en"):
#                 deepgram_language = "en-US"
#             elif language_code.startswith("hi"):
#                 deepgram_language = "hi"  # Hindi
#             elif language_code.startswith("ja"):
#                 deepgram_language = "ja"  # Japanese
#             elif language_code.startswith("ta"):
#                 deepgram_language = "ta"  # Tamil
#             elif language_code.startswith("te"):
#                 deepgram_language = "te"  # Telugu
#             elif language_code.startswith("mr"):
#                 deepgram_language = "mr"  # Marathi
#             else:
#                 # Default to English if unknown
#                 deepgram_language = "en-US"
#                 logger.warning(f"[STT] Unknown language code: {language_code}, defaulting to en-US")
            
#             return deepgram.STT(
#                 api_key=DEEPGRAM_API_KEY,
#                 language=deepgram_language,
#             )
            
#     except Exception as e:
#         logger.error(f"[STT] Error creating STT instance: {e}")
#         # Fallback to Deepgram English
#         logger.warning("[STT] Falling back to Deepgram English")
#         return deepgram.STT(
#             api_key=DEEPGRAM_API_KEY,
#             language="en-US",
#         )

# def _build_transcript_from_history(session) -> List[Dict[str, Any]]:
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
#     try:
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
#     try:
#         agent_id = request.query_params.get("agentId")
#         if not agent_id:
#             return JSONResponse(
#                 content={"error": "agentId query parameter is required"},
#                 status_code=400
#             )
        
#         config_update = await request.json()
        
#         backend_update = {}
#         field_mapping = {
#             "voice": "voice",
#             "language": "language",
#             "speed": "speed",
#             "temperature": "temperature",
#             "greeting": "greeting",
#             "prompt": "basePrompt",
#             "basePrompt": "basePrompt",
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
#                             "prompt": updated_config.get("basePrompt"),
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
# async def get_token(
#     identity: Optional[str] = None,
#     name: Optional[str] = None,
#     room: Optional[str] = None,
#     agentId: Optional[str] = None,
#     userRole: Optional[str] = None,
#     email: Optional[str] = None 
# ):
#     """
#     Generate LiveKit access token for client connections.
    
#     Args:
#         identity: User identity (optional, auto-generated if not provided)
#                  For viewers, should be "viewer-{uuid}" pattern
#         name: User name (optional, defaults to "User")
#         room: Room name (optional, auto-generated if not provided)
#         agentId: Agent ID to include in room name and metadata
#         userRole: User role ("developer", "admin", "user", or "viewer") - used to determine if viewer mode should be enabled
    
#     Returns:
#         JSON with room name and JWT token
#     """
#     try:
#         # If identity is provided, use it (especially important for viewer pattern detection)
#         # Otherwise, generate one
#         if identity is None:
#             identity = f"user-{uuid.uuid4()}"
#         else:
#             logger.info(f"Token requested with provided identity: {identity}")
        
#         # Detect viewer from identity pattern if userRole not provided
#         if userRole is None and identity.startswith("viewer-"):
#             userRole = "viewer"
#             logger.info(f"Detected viewer from identity pattern: {identity}")
        
#         if name is None:
#             name = "User"

#         if room is None:
#             room_name = f"room-{uuid.uuid4().hex[:8]}"
#         else:
#             room_name = room

#         if agentId:
#             room_name = f"room-{agentId}-{uuid.uuid4().hex[:8]}"
#             logger.info(f"Token generated with agentId: {agentId} for room: {room_name}")

#         # Build room metadata with agentId and userRole
        
#         room_metadata = {}
#         if agentId:
#             room_metadata["agentId"] = agentId
#         if userRole:
#             room_metadata["userRole"] = userRole
#             room_metadata["role"] = userRole  # Also set "role" for backward compatibility
#             logger.info(f"Token generated with userRole: {userRole} for room: {room_name}")
        
#         if email:
#             room_metadata["email"] = email
#             logger.info(f"Token generated with email: {email}")
#         if name:
#             room_metadata["userName"] = name  # Use 'userName' to avoid conflict with token's 'name'
#             logger.info(f"Token generated with userName: {name}")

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
        
#         # Set room metadata if available
#         if room_metadata:
#             token.with_metadata(json.dumps(room_metadata))
        
#         jwt = token.to_jwt()

#         logger.info(f"Token generated for identity={identity}, room={room_name}, userRole={userRole or 'not specified'}")
        
#         return JSONResponse(content={
#             "room": room_name,
#             "token": jwt
#         })
    
#     except Exception as e:
#         logger.error(f"Error generating token: {e}")
#         return JSONResponse(content={"error": str(e)}, status_code=500)

# class Language(Enum):
#     ENGLISH = "english"
#     ARABIC = "arabic"
#     JAPANESE = "japanese"
#     HINDI = "hindi"
#     TAMIL = "tamil"
#     TELUGU = "telugu"
#     MARATHI = "marathi"

# @dataclass
# class Note:
#     id: str
#     content: str
#     timestamp: str

# @dataclass
# class UserData:
#     ctx: JobContext
#     notes: List[Note] = field(default_factory=list)
#     user_name: Optional[str] = None
#     language_preference: Language = Language.ENGLISH
#     language_switch_lock: bool = False
#     participant: Dict[str, Any] = field(default_factory=dict)
#     participant_id: Optional[str] = None
#     started_at_dt: Optional[datetime] = None
#     user_role: Optional[str] = None  # User role: "developer", "admin", "user", or "viewer"
#     is_viewer: bool = False  # Flag to indicate if user is a viewer
#     user_email: Optional[str] = None  # ⭐ ADD THIS LINE

# QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "documents")

# _qdrant_client = QdrantClient(
#     url=os.getenv("QDRANT_URL"),
# )

# openai_client.api_key = os.getenv("OPENAI_API_KEY")

# def _get_query_embedding(text: str) -> List[float]:
#     try:
#         if not GEMINI_API_KEY:
#             raise RuntimeError("GEMINI_API_KEY not set - cannot generate embeddings")
        
#         result = genai.embed_content(
#             model="models/text-embedding-004",
#             content=text,
#             task_type="retrieval_query"
#         )
        
#         embedding = result['embedding']
        
#         logger.debug(f"[Embedding] Generated 768D embedding for query: {text[:50]}...")
#         return embedding
        
#     except Exception as e:
#         logger.error(f"[Embedding] Error generating Gemini embedding: {e}")
#         raise RuntimeError(f"Failed to generate embedding: {e}")

# def _create_kb_search_tool(agent_id: Optional[str] = None):
#     @function_tool()
#     async def search_knowledge_base(query: str) -> str:
#         return await _search_knowledge_base(query, agent_id=agent_id)
    
#     return search_knowledge_base

# async def _search_knowledge_base(query: str, agent_id: Optional[str] = None) -> str:
#     try:
#         logger.info(f"[Qdrant KB] Searching knowledge base for query: {query}, agentId: {agent_id}")
        
#         filter_conditions = []
#         if agent_id:
#             filter_conditions.append(
#                 FieldCondition(key="agentId", match=MatchValue(value=agent_id))
#             )
#         else:
#             logger.warning("[Qdrant KB] No agentId provided - searching all documents (not recommended)")
        
#         query_vec = await asyncio.to_thread(_get_query_embedding, query)

#         search_kwargs = {
#             "collection_name": QDRANT_COLLECTION,
#             "query_vector": query_vec,
#             "limit": 3,
#             "search_params": SearchParams(
#                 hnsw_ef=128,
#                 exact=False
#             ),
#         }
        
#         if agent_id and filter_conditions:
#             search_kwargs["query_filter"] = Filter(must=filter_conditions)
#             logger.info(f"[Qdrant KB] Filtering by agentId: {agent_id}")

#         results = await asyncio.to_thread(
#             _qdrant_client.search,
#             **search_kwargs
#         )

#         if not results:
#             logger.info(f"[Qdrant KB] No relevant results found (agentId: {agent_id or 'all'})")
#             return "No relevant information found in the knowledge base."

#         snippets = []
#         for r in results:
#             payload = r.payload or {}
#             title = payload.get("title", "").strip()
#             description = payload.get("description", "").strip()
            
#             if title and description:
#                 txt = f"{title}\n\n{description}"
#             elif title:
#                 txt = title
#             elif description:
#                 txt = description
#             else:
#                 continue
            
#             snippets.append(txt.strip())
        
#         if not snippets:
#             return "No relevant information found in the knowledge base."

#         combined = "\n---\n".join(snippets)
#         logger.info(f"[Qdrant KB] Found {len(snippets)} semantic matches (agentId: {agent_id or 'all'})")
        
#         return f"{combined[:1200]}"
    
#     except Exception as e:
#         logger.error(f"[Qdrant KB] Error retrieving information: {e}")
#         return f"Error retrieving information: {e}"


# async def should_use_knowledge_base(query: str) -> bool:
#     try:
#         logger.info(f"[KB Classifier] Analyzing query: '{query}'")
        
#         response = await asyncio.to_thread(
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
#             logger.info(f"[KB Classifier] MIGHT NEED KB - LLM will decide via function tool")
#         else:
#             logger.info(f"[KB Classifier] OBVIOUS NON-KB - Skipping KB search (greeting/acknowledgment)")
        
#         return needs_kb
        
#     except asyncio.TimeoutError:
#         logger.warning(f"[KB Classifier] TIMEOUT - Defaulting to let LLM decide")
#         return True
        
#     except Exception as e:
#         logger.warning(f"[KB Classifier] ERROR: {e} - Defaulting to let LLM decide")
#         return True


# class AcmevoiceAgent(Agent):
    
#     def __init__(self, config=None, agent_id: Optional[str] = None, is_viewer: bool = False) -> None:
#         if config is None:
#             config = load_config(agent_id=agent_id, is_viewer=is_viewer)
        
#         base_prompt = config.get("prompt", "")
#         guardrails = config.get("guardrails", "")
#         company_name = config.get("companyName", "")  # Will be empty for viewers (context isolation)
#         company_profile = config.get("companyProfile", "")  # Will be empty for viewers (context isolation)
        
#         configured_voice = config.get("voice")
#         configured_language = config.get("language")
#         configured_speed = config.get("speed", 1.0)
        
#         instructions = _build_system_prompt(
#             base_prompt=base_prompt,
#             company_name=company_name,
#             company_profile=company_profile,
#             guardrails=guardrails
#         )
        
#         if instructions:
#             prompt_preview = instructions[:200] if len(instructions) > 200 else instructions
#             logger.info(f"[AcmevoiceAgent.__init__] Using prompt (preview): {prompt_preview}...")
#             if company_name:
#                 logger.info(f"[AcmevoiceAgent.__init__] Company context included: {company_name}")
#             elif is_viewer:
#                 logger.info(f"[AcmevoiceAgent.__init__] VIEWER MODE: Company context excluded (context isolation)")
#         else:
#             logger.warning("[AcmevoiceAgent.__init__] WARNING: No prompt found in config!")
        
#         logger.info(f"[AcmevoiceAgent.__init__] TTS Configuration:")
#         logger.info(f"  - Voice: {configured_voice}")
#         logger.info(f"  - Language: {configured_language}")
#         logger.info(f"  - Speed: {configured_speed}")
#         logger.info(f"  - Viewer Mode: {is_viewer}")
        
#         # Only add knowledge base tool instructions and register tool if NOT a viewer
#         if not is_viewer:
#             instructions += "\n\nYou have access to a knowledge base search tool (search_knowledge_base). Use this tool whenever you need to find specific information, facts, or details from stored documents or knowledge that would help answer the user's question. The tool searches through available documents using semantic search to find the most relevant information. Use it proactively when users ask questions that might be answered by information in the knowledge base."
#             logger.info("Initializing AcmevoiceAgent with HYBRID KB (Realtime API + Tool-based KB Search)")
#             kb_tool = _create_kb_search_tool(agent_id)
#             self._kb_tool = kb_tool
#         else:
#             logger.info("Initializing AcmevoiceAgent in VIEWER MODE - Knowledge base and product catalogue disabled")
#             self._kb_tool = None
        
#         self._agent_id = agent_id
#         self._is_viewer = is_viewer
        
#         # super().__init__(
#         #     instructions=instructions,
            
#         #     llm=openai.realtime.RealtimeModel(
#         #         modalities=["text", "audio"],
#         #         temperature=config.get("temperature"),
#         #         turn_detection={
#         #             "type": "server_vad",
#         #             "threshold": 0.5,
#         #             "prefix_padding_ms": 300,
#         #             "silence_duration_ms": 500,
#         #         },
#         #     ),
            
#         #     tts=google.TTS(
#         #         voice_name=configured_voice or "en-IN-Chirp3-HD-Sulafat",
#         #         language=configured_language or "en-IN",
#         #         speaking_rate=configured_speed,
#         #     ),
            
#         #     vad=silero.VAD.load(
#         #         activation_threshold=1.2,
#         #         min_silence_duration=1.1
#         #     ),
#         # )
#         # Select STT based on configured language
# # Select STT based on configured language (Google for Arabic, Deepgram for others)
#         selected_stt = _get_stt_for_language(configured_language or "en-IN")

#         logger.info(f"[AcmevoiceAgent.__init__] STT Provider: {type(selected_stt).__name__}")
#         logger.info(f"[AcmevoiceAgent.__init__] Language: {configured_language}")
        
#         super().__init__(
#             instructions=instructions,
            
#             llm=openai.LLM(
#                 model="gpt-4o",
#                 temperature=config.get("temperature", 0.0),
#             ),
            
#             stt=selected_stt,  # Dynamic STT based on language (Google for Arabic, Deepgram for others)
            
#             tts=google.TTS(
#                 voice_name=configured_voice or "en-IN-Chirp3-HD-Sulafat",
#                 language=configured_language or "en-IN",
#                 speaking_rate=configured_speed,
#             ),
            
#             vad=silero.VAD.load(
#                 activation_threshold=1.2,
#                 min_silence_duration=1.1
#             ),
#         )
        
#         if not is_viewer:
#             logger.info("Knowledge base search tool created - will be registered when session starts")
#         else:
#             logger.info("VIEWER MODE: Knowledge base search tool disabled")

#     # async def _set_language_directive(self, lang_pref: Language):
#     #     try:
#     #         chat_ctx = self.chat_ctx.copy()
            
#     #         chat_ctx.items = [i for i in chat_ctx.items if not (i.role == "system" and "respond in" in i.content.lower())]
            
#     #         if lang_pref == Language.ARABIC:
#     #             chat_ctx.add_message(role="system", content="You should now respond in Arabic.")
#     #             self.tts.voice_name = "ar-XA-Chirp3-HD-Achernar"
#     #             self.tts.language = "ar-XA"
#     #             logger.info("Language switched to Arabic")
            
#     #         elif lang_pref == Language.JAPANESE:
#     #             chat_ctx.add_message(role="system", content="You should now respond in Japanese.")
#     #             self.tts.voice_name = "ja-JP-Chirp3-HD-Achernar"
#     #             self.tts.language = "ja-JP"
#     #             logger.info("Language switched to Japanese")
            
#     #         else:
#     #             chat_ctx.add_message(role="system", content="You should now respond in English.")
#     #             self.tts.voice_name = "en-IN-Chirp3-HD-Sulafat"
#     #             self.tts.language = "en-IN"
#     #             logger.info("Language switched to English")

#     #         await self.update_chat_ctx(chat_ctx)
            
#     #     except Exception as e:
#     #         logger.error(f"Error setting language directive: {e}")
#     async def _set_language_directive(self, lang_pref: Language):
#         try:
#             chat_ctx = self.chat_ctx.copy()
            
#             chat_ctx.items = [i for i in chat_ctx.items if not (i.role == "system" and "respond in" in i.content.lower())]
            
#             if lang_pref == Language.ARABIC:
#                 chat_ctx.add_message(role="system", content="You should now respond in Arabic.")
#                 self.tts.voice_name = "ar-XA-Chirp3-HD-Achernar"
#                 self.tts.language = "ar-XA"
                
#                 # ⭐ Switch to Google STT for Arabic
#                 self.stt = _get_stt_for_language("ar-XA")
#                 logger.info("Language switched to Arabic (TTS + STT switched to Google)")
            
#             elif lang_pref == Language.JAPANESE:
#                 chat_ctx.add_message(role="system", content="You should now respond in Japanese.")
#                 self.tts.voice_name = "ja-JP-Chirp3-HD-Achernar"
#                 self.tts.language = "ja-JP"
                
#                 # ⭐ NEW: Switch to Deepgram STT for Japanese
#                 self.stt = _get_stt_for_language("ja-JP")
#                 logger.info("Language switched to Japanese (TTS + STT switched to Deepgram)")
            
#             elif lang_pref == Language.HINDI:
#                 chat_ctx.add_message(role="system", content="You should now respond in Hindi.")
#                 self.tts.voice_name = "hi-IN-Chirp3-HD-Achernar"  # Google TTS Hindi voice
#                 self.tts.language = "hi-IN"
                
#                 # ⭐ Switch to Deepgram STT for Hindi
#                 self.stt = _get_stt_for_language("hi-IN")
#                 logger.info("Language switched to Hindi (TTS + STT switched to Deepgram)")
            
#             elif lang_pref == Language.TAMIL:
#                 chat_ctx.add_message(role="system", content="You should now respond in Tamil.")
#                 self.tts.voice_name = "ta-IN-Chirp3-HD-Achernar"  # Google TTS Tamil voice
#                 self.tts.language = "ta-IN"
                
#                 # ⭐ Switch to Deepgram STT for Tamil
#                 self.stt = _get_stt_for_language("ta-IN")
#                 logger.info("Language switched to Tamil (TTS + STT switched to Deepgram)")
            
#             elif lang_pref == Language.TELUGU:
#                 chat_ctx.add_message(role="system", content="You should now respond in Telugu.")
#                 self.tts.voice_name = "te-IN-Chirp3-HD-Achernar"  # Google TTS Telugu voice
#                 self.tts.language = "te-IN"
                
#                 # ⭐ Switch to Deepgram STT for Telugu
#                 self.stt = _get_stt_for_language("te-IN")
#                 logger.info("Language switched to Telugu (TTS + STT switched to Deepgram)")
            
#             elif lang_pref == Language.MARATHI:
#                 chat_ctx.add_message(role="system", content="You should now respond in Marathi.")
#                 self.tts.voice_name = "mr-IN-Chirp3-HD-Achernar"  # Google TTS Marathi voice
#                 self.tts.language = "mr-IN"
                
#                 # ⭐ Switch to Deepgram STT for Marathi
#                 self.stt = _get_stt_for_language("mr-IN")
#                 logger.info("Language switched to Marathi (TTS + STT switched to Deepgram)")
            
#             else:
#                 chat_ctx.add_message(role="system", content="You should now respond in English.")
#                 self.tts.voice_name = "en-IN-Chirp3-HD-Sulafat"
#                 self.tts.language = "en-IN"
                
#                 # ⭐ NEW: Switch to Deepgram STT for English
#                 self.stt = _get_stt_for_language("en-IN")
#                 logger.info("Language switched to English (TTS + STT switched to Deepgram)")

#             await self.update_chat_ctx(chat_ctx)
            
#         except Exception as e:
#             logger.error(f"Error setting language directive: {e}")
    
#     async def on_enter(self) -> None:
#         try:
#             logger.info("Agent session started - on_enter() called")
            
#             # Check if user is a viewer from session userdata
#             is_viewer = False
#             if hasattr(self.session, 'userdata') and self.session.userdata:
#                 is_viewer = getattr(self.session.userdata, "is_viewer", False) or getattr(self, "_is_viewer", False)
#                 if is_viewer:
#                     logger.info("[on_enter] VIEWER MODE: Knowledge base and product catalogue disabled")
#                     logger.info("[on_enter] VIEWER MODE: Company context excluded via context isolation")
            
#             # Only register KB tool if NOT a viewer
#             if not is_viewer and hasattr(self, '_kb_tool') and self._kb_tool:
#                 try:
#                     chat_ctx = self.chat_ctx.copy()
                    
#                     if hasattr(chat_ctx, 'register_tool'):
#                         chat_ctx.register_tool(self._kb_tool)
#                         await self.update_chat_ctx(chat_ctx)
#                         logger.info("KB search tool registered via chat context")
#                     elif hasattr(self, 'register_tool'):
#                         self.register_tool(self._kb_tool)
#                         logger.info("KB search tool registered via agent")
#                     else:
#                         logger.info("KB search tool is available - OpenAI Realtime may auto-detect function_tool decorated functions")
#                         logger.info("Tool will be called automatically when LLM decides it's needed")
#                 except Exception as e:
#                     logger.error(f"Error registering KB tool: {e}")
#                     logger.info("Continuing without explicit tool registration - tool may still work via function_tool decorator")
#             elif is_viewer:
#                 logger.info("[on_enter] VIEWER MODE: Skipping KB tool registration")
            
#             chat_ctx = self.chat_ctx.copy()
            
#             agent_id = None
#             if hasattr(self.session, 'userdata') and self.session.userdata:
#                 agent_id = getattr(self.session.userdata, "agentId", None)
            
#             config = load_config(agent_id=agent_id, is_viewer=is_viewer)
            
#             base_prompt = config.get("prompt", "")
#             guardrails = config.get("guardrails", "")
#             company_name = config.get("companyName", "")  # Will be empty for viewers (context isolation)
#             company_profile = config.get("companyProfile", "")  # Will be empty for viewers (context isolation)
            
#             full_prompt = _build_system_prompt(
#                 base_prompt=base_prompt,
#                 company_name=company_name,
#                 company_profile=company_profile,
#                 guardrails=guardrails
#             )
            
#             if full_prompt:
#                 prompt_preview = full_prompt[:200] if len(full_prompt) > 200 else full_prompt
#                 logger.info(f"[on_enter] Using prompt from config (preview): {prompt_preview}...")
#                 if company_name:
#                     logger.info(f"[on_enter] Company context included: {company_name}")
#                 elif is_viewer:
#                     logger.info(f"[on_enter] VIEWER MODE: Company context excluded (context isolation)")
#             else:
#                 logger.error("[on_enter] ERROR: No prompt found in config!")
            
#             configured_voice = config.get("voice")
#             configured_language = config.get("language")
#             configured_speed = config.get("speed", 1.0)
            
#             if configured_voice:
#                 self.tts.voice_name = configured_voice
#                 logger.info(f"[on_enter] TTS voice updated to: {configured_voice}")
#             else:
#                 logger.warning(f"[on_enter] No voice in config, using default: {self.tts.voice_name}")
            
#             if configured_language:
#                 self.tts.language = configured_language
#                 logger.info(f"[on_enter] TTS language updated to: {configured_language}")
#             else:
#                 logger.warning(f"[on_enter] No language in config, using default: {self.tts.language}")
            
#             if configured_speed:
#                 self.tts.speaking_rate = configured_speed
#                 logger.info(f"[on_enter] TTS speed updated to: {configured_speed}")
            
#             chat_ctx.items = [i for i in chat_ctx.items if i.role != "system"]
            
#             chat_ctx.add_message(role="system", content=full_prompt)
#             await self.update_chat_ctx(chat_ctx)
#             logger.info("System prompt from agent configuration added to chat context")

#             ud = self.session.userdata
            
#             if configured_language and configured_language.startswith("ar"):
#                 ud.language_preference = Language.ARABIC
#                 logger.info(f"[on_enter] Initial language preference set to ARABIC (from config: {configured_language})")
#                 logger.info(f"[on_enter] TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             elif configured_language and configured_language.startswith("ja"):
#                 ud.language_preference = Language.JAPANESE
#                 logger.info(f"[on_enter] Initial language preference set to JAPANESE (from config: {configured_language})")
#                 logger.info(f"[on_enter] TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             elif configured_language and configured_language.startswith("en"):
#                 ud.language_preference = Language.ENGLISH
#                 logger.info(f"[on_enter] Initial language preference set to ENGLISH (from config: {configured_language})")
#                 logger.info(f"[on_enter] TTS is configured: voice={self.tts.voice_name}, language={self.tts.language}")
                
#             else:
#                 ud.language_preference = Language.ENGLISH
#                 logger.warning(f"[on_enter] Unknown language in config: {configured_language}, defaulting to ENGLISH")
#                 logger.warning(f"[on_enter] TTS settings: voice={self.tts.voice_name}, language={self.tts.language}")

#             base_greeting = config.get("greeting", "")
#             greet = _build_greeting(greeting=base_greeting, company_name=company_name)
            
#             await self.session.say(greet, allow_interruptions=True)
#             logger.info(f"Greeting sent: {greet}")
#             if company_name:
#                 logger.info(f"[on_enter] Greeting includes company name: {company_name}")
#             elif is_viewer:
#                 logger.info(f"[on_enter] VIEWER MODE: Greeting without company name (context isolation)")
            
#             chat_ctx.add_message(role="assistant", content=greet)
#             await self.update_chat_ctx(chat_ctx)

#             pid = getattr(self.session.userdata, "participant_id", None)
#             logger.info(f"[GREETING] participant_id={pid}, language_preference={ud.language_preference.value}, is_viewer={is_viewer}")

            
#         except Exception as e:
#             logger.error(f"Error in on_enter: {e}", exc_info=True)

#     async def on_transcript(self, segment) -> None:
#         try:
#             ud = self.session.userdata
            
#             if ud.language_switch_lock:
#                 await super().on_transcript(segment)
#                 return
            
#             lang_code = (segment.language or "").lower()
#             transcript_text = segment.text.strip()
            
#             logger.info(f"[Transcript] User said: '{transcript_text}' | Language: {lang_code}")

#             # Check if user is a viewer - if so, skip knowledge base entirely
#             is_viewer = getattr(ud, "is_viewer", False) or getattr(self, "_is_viewer", False)
            
#             if is_viewer:
#                 logger.info(f"[KB Pipeline] VIEWER MODE: Skipping knowledge base search - responding from prompt only")
#             else:
#                 word_count = len(transcript_text.split())
                
#                 if word_count >= 3:
#                     needs_kb = await should_use_knowledge_base(transcript_text)
                    
#                     if not needs_kb:
#                         logger.info(f"[KB Pipeline] FAST-PATH: Classifier suggests non-KB query (greeting/acknowledgment)")
#                         logger.info(f"[KB Pipeline] LLM still has KB tool available - will decide based on context")
#                     else:
#                         logger.info(f"[KB Pipeline] NORMAL-PATH: Query might need KB - LLM will decide via function tool")
#                 else:
#                     logger.info(f"[KB Pipeline] FAST-PATH: Short query ({word_count} words) - skipping classifier")

#             if lang_code.startswith("ar") and ud.language_preference != Language.ARABIC:
#                 if any('\u0600' <= char <= '\u06FF' for char in transcript_text):
#                     logger.info("[Language] Switching to ARABIC")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.ARABIC
#                     await self._set_language_directive(Language.ARABIC)
#                     await self.session.say("حسنًا، الآن سنتحدث باللغة العربية.", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("ja") and ud.language_preference != Language.JAPANESE:
#                 if any('\u3040' <= char <= '\u309F' or '\u30A0' <= char <= '\u30FF' or '\u4E00' <= char <= '\u9FAF' for char in transcript_text):
#                     logger.info("[Language] Switching to JAPANESE")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.JAPANESE
#                     await self._set_language_directive(Language.JAPANESE)
#                     await self.session.say("わかりました。日本語で続けます。", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("hi") and ud.language_preference != Language.HINDI:
#                 # Detect Hindi characters (Devanagari script)
#                 if any('\u0900' <= char <= '\u097F' for char in transcript_text):
#                     logger.info("[Language] Switching to HINDI")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.HINDI
#                     await self._set_language_directive(Language.HINDI)
#                     await self.session.say("ठीक है, अब मैं हिंदी में बात करूंगा।", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("ta") and ud.language_preference != Language.TAMIL:
#                 # Detect Tamil characters
#                 if any('\u0B80' <= char <= '\u0BFF' for char in transcript_text):
#                     logger.info("[Language] Switching to TAMIL")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.TAMIL
#                     await self._set_language_directive(Language.TAMIL)
#                     await self.session.say("சரி, இப்போது தமிழில் தொடர்கிறேன்.", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("te") and ud.language_preference != Language.TELUGU:
#                 # Detect Telugu characters
#                 if any('\u0C00' <= char <= '\u0C7F' for char in transcript_text):
#                     logger.info("[Language] Switching to TELUGU")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.TELUGU
#                     await self._set_language_directive(Language.TELUGU)
#                     await self.session.say("సరే, ఇప్పుడు తెలుగులో కొనసాగిస్తాను.", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("mr") and ud.language_preference != Language.MARATHI:
#                 # Detect Marathi characters (Devanagari script)
#                 if any('\u0900' <= char <= '\u097F' for char in transcript_text):
#                     logger.info("[Language] Switching to MARATHI")
                    
#                     ud.language_switch_lock = True
#                     ud.language_preference = Language.MARATHI
#                     await self._set_language_directive(Language.MARATHI)
#                     await self.session.say("ठीक आहे, आता मी मराठीत बोलतो.", allow_interruptions=True)
#                     await asyncio.sleep(1)
#                     ud.language_switch_lock = False

#             elif lang_code.startswith("en") and ud.language_preference != Language.ENGLISH:
#                 logger.info("[Language] Switching to ENGLISH")
                
#                 ud.language_switch_lock = True
#                 ud.language_preference = Language.ENGLISH
#                 await self._set_language_directive(Language.ENGLISH)
#                 await self.session.say("Sure, I'll continue in English.", allow_interruptions=True)
#                 await asyncio.sleep(1)
#                 ud.language_switch_lock = False

#             await super().on_transcript(segment)
            
#         except Exception as e:
#             logger.error(f"[Transcript] ERROR in on_transcript: {e}", exc_info=True)
#             await super().on_transcript(segment)

# def _participant_snapshot(p) -> Dict[str, Any]:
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

# # def save_session_to_mongo(session, room_name: str) -> Optional[str]:
# #     try:
# #         with MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000) as client:
# #             db = client[DB_NAME]
# #             collection = db[MONGO_COLLECTION]

# #             started_iso = (session.userdata.started_at_dt.isoformat(timespec="seconds").replace("+00:00", "Z")
# #                            if session.userdata.started_at_dt else _now_iso_utc())
# #             ended_iso = _now_iso_utc()

# #             try:
# #                 duration_seconds = int(
# #                     (datetime.fromisoformat(ended_iso.replace("Z","+00:00")) -
# #                      datetime.fromisoformat(started_iso.replace("Z","+00:00"))).total_seconds()
# #                 )
# #             except Exception:
# #                 duration_seconds = 0

# #             participant = session.userdata.participant or {}
# #             participant_id = session.userdata.participant_id or participant.get("participant_id") or str(uuid.uuid4())

# #             doc = {
# #                 "session_id": str(uuid.uuid4()),
# #                 "room": {"name": room_name},
# #                 "agent_identity": os.getenv("AGENT_IDENTITY"),

# #                 "participant": {
# #                     "participant_id": participant_id,
# #                     "identity": participant.get("identity"),
# #                     "metadata": participant.get("metadata"),
# #                     "attributes": participant.get("attributes"),
# #                     "joined_at": participant.get("joined_at"),
# #                 },

# #                 "language_preference": (
# #                     session.userdata.language_preference.value
# #                     if getattr(session.userdata, "language_preference", None) else None
# #                 ),

# #                 "transcript": _build_transcript_from_history(session),

# #                 "started_at": started_iso,
# #                 "ended_at": ended_iso,
# #                 "duration": {"seconds": duration_seconds, "hms": _hms(duration_seconds)},
# #             }

# #             res = collection.insert_one(doc)
# #             logger.info(f"[Mongo] Session data successfully saved to MongoDB!")
# #             logger.info(f"[Mongo] Database: {DB_NAME}, Collection: {MONGO_COLLECTION}")
# #             logger.info(f"[Mongo] Document ID: {res.inserted_id}")
# #             logger.info(f"[Mongo] Participant ID: {participant_id}, Room: {room_name}")
# #             return str(res.inserted_id)
# #     except Exception as e:
# #         logger.error(f"[Mongo] Failed to save session: {e}")
# #         return None
# # Add this function after the MongoDB configuration section, before the load_config function
# def save_session_to_mongo(session, room_name: str, user_identity: str, start_time: datetime) -> str:
#     """
#     Save the agent session conversation history to MongoDB.
    
#     Args:
#         session: The AgentSession object containing conversation history
#         room_name: The LiveKit room name
#         user_identity: The user's identity from the token
#         start_time: When the session started
    
#     Returns:
#         The MongoDB document ID as a string
#     """
#     try:
#         logger.info(f"🔧 Attempting MongoDB save to {DB_NAME}.{MONGO_COLLECTION}")
        
#         client = MongoClient(MONGO_URI)
#         db = client[DB_NAME]
#         collection = db[MONGO_COLLECTION]
        
#         # Get conversation history from your session
#         transcript = _build_transcript_from_history(session)
        
#         # Calculate session duration
#         end_time = datetime.now(timezone.utc)
#         duration_seconds = int((end_time - start_time).total_seconds())

#         user_email = getattr(session.userdata, "user_email", None) if hasattr(session, 'userdata') else None
#         user_name = getattr(session.userdata, "user_name", None) if hasattr(session, 'userdata') else None
        
#         # Create document to save
#         doc = {
#             "session_id": str(uuid.uuid4()),
#             "room_name": room_name,
#             "user_identity": user_identity,
#             "conversation": transcript,
#             "started_at": start_time.isoformat(),
#             "ended_at": end_time.isoformat(),
#             "duration_seconds": duration_seconds,
#             "duration_hms": _hms(duration_seconds),
#             "message_count": len(transcript),
#             "timestamp": _now_iso_utc(),
#             # Add agent ID if available
#             "agent_id": getattr(session.userdata, "agentId", None) if hasattr(session, 'userdata') else None,
#             # Add user role if available
#             "user_role": getattr(session.userdata, "user_role", None) if hasattr(session, 'userdata') else None,
#             # Add viewer flag if available
#             "is_viewer": getattr(session.userdata, "is_viewer", False) if hasattr(session, 'userdata') else False,
#             # Add language preference
#             "language_preference": (
#                 session.userdata.language_preference.value
#                 if hasattr(session, 'userdata') and hasattr(session.userdata, 'language_preference') else None
#             ),
#             "user_email": user_email,
#             "user_name": user_name,
#         }
        
#         # Insert into MongoDB
#         result = collection.insert_one(doc)
#         client.close()
        
#         logger.info(f"✅ Session saved to MongoDB!")
#         logger.info(f"✅ Document ID: {result.inserted_id}")
#         logger.info(f"✅ Messages saved: {len(transcript)}")
#         logger.info(f"✅ Duration: {_hms(duration_seconds)}")
#         if user_email:
#             logger.info(f"✅ User email: {user_email}")
#         if user_name:
#             logger.info(f"✅ User name: {user_name}")
        
#         return str(result.inserted_id)
        
#     except Exception as e:
#         logger.error(f"❌ Failed to save session to MongoDB: {e}", exc_info=True)
#         return None


# async def entrypoint(ctx: JobContext):
#     try:
#         logger.info("Connecting to room...")
#         await ctx.connect()
#         logger.info("Connected to room successfully")

#         session_start_time = datetime.now(timezone.utc)
#         logger.info(f"⏰ Session start time: {session_start_time}")

#         participant = await ctx.wait_for_participant()
#         snap = _participant_snapshot(participant)
#         participant_id = snap["participant_id"]
#         logger.info(f"[PARTICIPANT:init] identity={snap.get('identity')} | assigned_id={participant_id}")

#         background_audio = BackgroundAudioPlayer(
#             ambient_sound=AudioConfig(BuiltinAudioClip.OFFICE_AMBIENCE, volume=1.5),
#             thinking_sound=[
#                 AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=0.8),
#                 AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=0.7),
#             ],
#         )
        
#         session = AgentSession(
#             userdata=UserData(ctx=ctx),
#             preemptive_generation=True,
#         )
#         session.userdata.participant = snap
#         session.userdata.participant_id = participant_id
#         session.userdata.user_name = participant_id
#         # Store identity early to avoid later lookups failing
#         session.userdata.user_identity = snap.get("identity") or getattr(participant, "identity", "unknown")
#         session.userdata.started_at_dt = datetime.now(timezone.utc)

#         logger.info("Starting agent session...")
        
#         agent_id = None
        
#         if ctx.room and hasattr(ctx.room, 'name') and ctx.room.name:
#             room_name = ctx.room.name
#             logger.info(f"Attempting to extract agentId from room name: {room_name}")
#             if room_name.startswith("room-"):
#                 remaining = room_name[5:]
#                 last_hyphen_idx = remaining.rfind("-")
#                 if last_hyphen_idx > 0:
#                     potential_agent_id = remaining[:last_hyphen_idx]
#                     random_suffix = remaining[last_hyphen_idx + 1:]
#                     if len(random_suffix) == 8 and all(c in '0123456789abcdef' for c in random_suffix.lower()):
#                         agent_id = potential_agent_id
#                         logger.info(f"Extracted agentId '{agent_id}' from room name: {room_name}")
        
#         # Extract user role from room metadata (always check, even if agentId was found from room name)
#         # user_role = None
#         # is_viewer = False
#         # user_email = None  
#         # user_name = None  
        
#         # Check room metadata
#         # if ctx.room:
#         #     logger.info(f"[ROLE DETECTION] Checking room metadata - has metadata attr: {hasattr(ctx.room, 'metadata')}")
#         #     if hasattr(ctx.room, 'metadata') and ctx.room.metadata:
#         #         logger.info(f"[ROLE DETECTION] Room metadata exists: {type(ctx.room.metadata)}, value: {str(ctx.room.metadata)[:200]}")
#         #         try:
#         #             import json
#         #             metadata = json.loads(ctx.room.metadata) if isinstance(ctx.room.metadata, str) else ctx.room.metadata
#         #             logger.info(f"[ROLE DETECTION] Parsed metadata type: {type(metadata)}, content: {metadata}")
#         #             if isinstance(metadata, dict):
#         #                 # Only get agentId from metadata if not already found
#         #                 if not agent_id:
#         #                     agent_id = metadata.get("agentId")
#         #                     if agent_id:
#         #                         logger.info(f"Extracted agentId from room metadata: {agent_id}")
#         #                 # Always check for userRole in metadata
#         #                 user_role = metadata.get("userRole") or metadata.get("role")
#         #                 if user_role == "viewer":
#         #                     is_viewer = True
#         #                 if user_role:
#         #                     logger.info(f"Extracted userRole from room metadata: {user_role} (is_viewer={is_viewer})")
#         #                 else:
#         #                     logger.info(f"[ROLE DETECTION] No userRole found in room metadata. Keys: {list(metadata.keys())}")
#         #         except Exception as e:
#         #             logger.warning(f"Could not parse room metadata: {e}", exc_info=True)
#         #     else:
#         #         logger.info(f"[ROLE DETECTION] Room metadata is None or doesn't exist")
#         # Extract user role, email, and name from participant metadata (token sets this)
#         user_role = None
#         is_viewer = False
#         user_email = None
#         user_name = None

#         participant_metadata_raw = getattr(participant, "metadata", None) or snap.get("metadata")
#         participant_metadata = {}
#         if participant_metadata_raw:
#             try:
#                 participant_metadata = (
#                     json.loads(participant_metadata_raw)
#                     if isinstance(participant_metadata_raw, str)
#                     else dict(participant_metadata_raw)
#                 )
#             except Exception as e:
#                 logger.warning(f"Could not parse participant metadata: {e}", exc_info=True)

#         if isinstance(participant_metadata, dict):
#             # Only get agentId from metadata if not already found
#             if not agent_id:
#                 agent_id = participant_metadata.get("agentId")
#                 if agent_id:
#                     logger.info(f"Extracted agentId from participant metadata: {agent_id}")

#             user_role = participant_metadata.get("userRole") or participant_metadata.get("role")
#             is_viewer = user_role == "viewer"
#             if user_role:
#                 logger.info(f"Extracted userRole from participant metadata: {user_role} (is_viewer={is_viewer})")
#             else:
#                 logger.info(f"[ROLE DETECTION] No userRole found in participant metadata.")

#             user_email = participant_metadata.get("email") or snap.get("attributes", {}).get("email")
#             user_name = participant_metadata.get("userName") or participant_metadata.get("name")

#             if user_email:
#                 logger.info(f"[USER INFO] Extracted email from participant metadata: {user_email}")
#             if user_name:
#                 logger.info(f"[USER INFO] Extracted name from participant metadata: {user_name}")

#         # Fallback: if agentId still missing, try room metadata just for agentId
#         if not agent_id and ctx.room and hasattr(ctx.room, "metadata") and ctx.room.metadata:
#             try:
#                 room_metadata = json.loads(ctx.room.metadata) if isinstance(ctx.room.metadata, str) else ctx.room.metadata
#                 if isinstance(room_metadata, dict):
#                     agent_id = room_metadata.get("agentId") or agent_id
#             except Exception as e:
#                 logger.warning(f"Could not parse room metadata for agentId fallback: {e}", exc_info=True)

#         # Check participant identity (e.g., "viewer-{uuid}" pattern) - PRIMARY METHOD
#         if hasattr(participant, 'identity') and participant.identity:
#             identity = participant.identity
#             logger.info(f"[ROLE DETECTION] Checking participant identity: {identity}")
#             if identity.startswith("viewer-") or identity == "viewer":
#                 user_role = "viewer"
#                 is_viewer = True
#                 logger.info(f"[ROLE DETECTION] ✅ Detected viewer from participant identity: {identity} (is_viewer={is_viewer})")
#             else:
#                 logger.info(f"[ROLE DETECTION] Participant identity does not match viewer pattern: {identity}")
        
#         # Also check participant attributes for userRole (fallback)
#         if not user_role and hasattr(participant, 'attributes') and participant.attributes:
#             logger.info(f"[ROLE DETECTION] Checking participant attributes: {participant.attributes}")
#             try:
#                 user_role = participant.attributes.get("userRole") or participant.attributes.get("role")
#                 if user_role == "viewer":
#                     is_viewer = True
#                 if user_role:
#                     logger.info(f"Extracted userRole from participant attributes: {user_role} (is_viewer={is_viewer})")
#             except Exception as e:
#                 logger.debug(f"Could not parse participant attributes: {e}")
        
#         if not user_role:
#             logger.info(f"[ROLE DETECTION] No userRole detected - defaulting to non-viewer mode")
        
#         if not agent_id:
#             agent_id = os.getenv("AGENT_ID")
#             if agent_id:
#                 logger.info(f"Using agentId from environment variable: {agent_id}")
        
#         if agent_id:
#             session.userdata.agentId = agent_id
#             logger.info(f"Using agent configuration for agentId: {agent_id}")
#         else:
#             error_msg = "agentId is required but not found. Please ensure agentId is passed in the room name or metadata."
#             logger.error(error_msg)
#             raise RuntimeError(error_msg)
        
#         # Store user role and viewer flag in session userdata
#         if user_role:
#             session.userdata.user_role = user_role
#         session.userdata.is_viewer = is_viewer

#         if user_email:
#             session.userdata.user_email = user_email
#             logger.info(f"[SESSION] Stored user_email in session: {user_email}")
#         if user_name:
#             session.userdata.user_name = user_name
#             logger.info(f"[SESSION] Stored user_name in session: {user_name}")

        
#         logger.info(f"[ENTRYPOINT] Loading configuration for agentId: {agent_id}")
#         logger.info(f"[ENTRYPOINT] User role: {user_role or 'unknown'}, Viewer mode: {is_viewer}")
#         current_config = load_config(agent_id=agent_id, is_viewer=is_viewer)
        
#         logger.info(f"[ENTRYPOINT] Configuration loaded successfully:")
#         logger.info(f"  - Language: {current_config.get('language', 'N/A')}")
#         logger.info(f"  - Voice: {current_config.get('voice', 'N/A')}")
#         logger.info(f"  - Speed: {current_config.get('speed', 'N/A')}")
#         logger.info(f"  - Temperature: {current_config.get('temperature', 'N/A')}")
#         logger.info(f"  - Has prompt: {'Yes' if current_config.get('prompt') else 'No'}")
#         logger.info(f"  - Has greeting: {'Yes' if current_config.get('greeting') else 'No'}")
#         logger.info(f"  - Viewer mode: {is_viewer}")

        
#         await session.start(
#             agent=AcmevoiceAgent(config=current_config, agent_id=agent_id, is_viewer=is_viewer),
#             room=ctx.room,
#             room_input_options=RoomInputOptions(
#                 noise_cancellation=noise_cancellation.BVCTelephony(),
#             ),
#         )
#         session_saved = False
#         async def shutdown_hook(reason: str = "session_ended"):
#             """Called when the session ends - saves conversation to MongoDB"""
#             nonlocal session_saved

#             if session_saved:
#                 logger.info(f"[shutdown_hook] Session already saved (reason={reason})")
#                 return

#             logger.info(f"\U0001f50c Session ending, reason: {reason}")
#             try:
#                 # Get user identity from stored participant snapshot or live participant
#                 user_identity = getattr(session.userdata, "user_identity", None) or "unknown"
#                 if user_identity == "unknown" and hasattr(participant, "identity"):
#                     user_identity = getattr(participant, "identity", "unknown")
                
#                 # Get room name
#                 room_name = ctx.room.name if ctx.room else "unknown-room"
                
#                 # Save to MongoDB
#                 doc_id = save_session_to_mongo(
#                     session=session,
#                     room_name=room_name,
#                     user_identity=user_identity,
#                     start_time=session_start_time
#                 )
                
#                 if doc_id:
#                     logger.info(f"\u2705 Successfully saved session to MongoDB: {doc_id}")
#                 else:
#                     logger.warning("\u26a0\ufe0f Session save returned None")
#                 session_saved = True
                    
#             except Exception as e:
#                 logger.error(f"\u274c Error in shutdown hook: {e}")
#         # Register the shutdown callback
#         # Note: LiveKit JobContext might not have add_shutdown_callback method
#         # We'll use a different approach for error handling
#         logger.info("📝 Session tracking initialized - will save on disconnect")
#         if hasattr(ctx, "add_shutdown_callback"):
#             try:
#                 ctx.add_shutdown_callback(lambda: asyncio.create_task(shutdown_hook("ctx_shutdown")))
#                 logger.info("Registered shutdown hook with JobContext")
#             except Exception as e:
#                 logger.warning(f"Could not register shutdown hook on JobContext: {e}")
#         try:
#             await background_audio.start(room=ctx.room, agent_session=session)
#             logger.info("Background audio started")
#         except Exception as e:
#             logger.warning(f"Failed to start background audio: {e}")
        
#         try:
#             while ctx.room is not None and not getattr(ctx.room, "is_closed", False):
#                 # If no remote participants remain, close the room to trigger cleanup/save
#                 if hasattr(ctx.room, "remote_participants"):
#                     rem_participants = getattr(ctx.room, "remote_participants", {})
#                     if isinstance(rem_participants, dict) and len(rem_participants) == 0:
#                         logger.info("No remote participants remain; closing room to flush session save.")
#                         try:
#                             await shutdown_hook("no_remote_participants")
#                         except Exception as e:
#                             logger.warning(f"shutdown_hook failed during participant drain: {e}")
#                         try:
#                             if hasattr(ctx.room, "disconnect"):
#                                 await ctx.room.disconnect()
#                             elif hasattr(ctx.room, "close"):
#                                 await ctx.room.close()
#                         except Exception as e:
#                             logger.warning(f"Failed to close room after participant drain: {e}")
#                         break
#                 await asyncio.sleep(1)
#         finally:
#             try:
#                 logger.info("🔄 Final cleanup - saving session to MongoDB...")
#                 # Get user identity
#                 user_identity = getattr(session.userdata, "user_identity", None) or "unknown"
#                 if user_identity == "unknown" and hasattr(participant, "identity"):
#                     user_identity = getattr(participant, "identity", "unknown")
                
#                 # Save session data (only if not already saved)
#                 if not session_saved:
#                     room_name = ctx.room.name if ctx.room else "unknown-room"
#                     doc_id = save_session_to_mongo(
#                         session=session,
#                         room_name=room_name,
#                         user_identity=user_identity,
#                         start_time=session_start_time
#                     )
                    
#                     if doc_id:
#                         logger.info(f"\u2705 Session successfully saved with ID: {doc_id}")
#                         session_saved = True
#                     else:
#                         logger.warning("\u26a0\ufe0f Session save returned None")
#             except Exception as e:
#                 logger.error(f"[Mongo] Failed to save session: {e}", exc_info=True)
#             try:
#                 await background_audio.aclose()
#                 logger.info("Background audio stopped")
#             except Exception as e:
#                 logger.warning(f"Error stopping background audio: {e}")
#             try:
#                 await session.aclose()
#                 logger.info("Agent session closed")
#             except Exception as e:
#                 logger.warning(f"Error closing session: {e}")
                
#     except Exception as e:
#         logger.error(f"Error in entrypoint: {e}", exc_info=True)
#         raise

# if __name__ == "__main__":
#     import threading
#     import uvicorn

#     def run_fastapi():
#         uvicorn.run(
#             fastapi_app,
#             host="0.0.0.0",
#             port=int(os.getenv("PORT", 9000)),
#             log_level="info"
#         )

#     threading.Thread(target=run_fastapi, daemon=True).start()
#     logger.info("FastAPI server started on port 9000")
#     logger.info("Available endpoints: /getToken, /config (GET/POST)")

#     room_name = os.getenv("ROOM_NAME", "realestate-room")
#     agent_identity = os.getenv("AGENT_IDENTITY", f"real-estate-collect-{uuid.uuid4().hex[:8]}")

#     logger.info(f"Starting agent with room={room_name}, identity={agent_identity}")

#     cli.run_app(
#         WorkerOptions(
#             entrypoint_fnc=entrypoint,
#         )
#     )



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
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "acmevoice_agent_sessions")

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

def load_config(agent_id: Optional[str] = None, is_viewer: bool = False):  
    """
    Load agent configuration from database.
    For viewers (is_viewer=True), company context is not loaded (context isolation).
    """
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
            logger.info(f"[CONFIG LOAD] agentId: {agent_id}, is_viewer: {is_viewer}")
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
                    # Context isolation: For viewers, don't load company data
                    if is_viewer:
                        logger.info(f"[CONFIG LOAD] VIEWER MODE: Excluding company context from config")
                        # Get company name to remove it from basePrompt and greeting if embedded
                        company_name_from_db = agent_doc.get("companyName", "")
                        company_profile_from_db = agent_doc.get("companyProfile", "")
                        base_prompt_raw = agent_doc.get("basePrompt", "")
                        greeting_raw = agent_doc.get("greeting", "")
                        
                        # Remove company name from basePrompt if it's embedded in the text
                        base_prompt_clean = base_prompt_raw
                        greeting_clean = greeting_raw
                        
                        if company_name_from_db:
                            import re
                            # Remove company name from prompt (case-insensitive, word boundaries)
                            company_name_escaped = re.escape(company_name_from_db)
                            base_prompt_clean = re.sub(r'\b' + company_name_escaped + r'\b', '[Company Name]', base_prompt_clean, flags=re.IGNORECASE)
                            greeting_clean = re.sub(r'\b' + company_name_escaped + r'\b', '[Company Name]', greeting_clean, flags=re.IGNORECASE)
                            # Also try simple replace for partial matches
                            base_prompt_clean = base_prompt_clean.replace(company_name_from_db, "[Company Name]")
                            greeting_clean = greeting_clean.replace(company_name_from_db, "[Company Name]")
                        
                        config_doc = {
                            "voice": agent_doc.get("voice", "hi-IN-Chirp3-HD-Sulafat"),
                            "language": agent_doc.get("language", "hi-IN"),
                            "speed": agent_doc.get("speed", 1.0),
                            "temperature": agent_doc.get("temperature", 0.0),
                            "greeting": greeting_clean,  # Cleaned greeting without company name
                            "prompt": base_prompt_clean,  # Cleaned prompt without company name
                            "guardrails": agent_doc.get("guardrails", ""),
                            "companyName": "",  # Context isolation: empty for viewers
                            "companyProfile": ""  # Context isolation: empty for viewers
                        }
                        logger.info(f"[CONFIG LOAD] VIEWER MODE: Removed company name from prompt and greeting")
                    else:
                        config_doc = {
                            "voice": agent_doc.get("voice", "hi-IN-Chirp3-HD-Sulafat"),
                            "language": agent_doc.get("language", "hi-IN"),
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
    """
    Build system prompt from components.
    Note: For viewers, company_name and company_profile should be empty strings (context isolation).
    """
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
    """
    Build greeting from components.
    Note: For viewers, company_name should be empty string (context isolation).
    """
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
    agentId: Optional[str] = None,
    userRole: Optional[str] = None,
    email: Optional[str] = None 
):
    """
    Generate LiveKit access token for client connections.
    
    Args:
        identity: User identity (optional, auto-generated if not provided)
                 For viewers, should be "viewer-{uuid}" pattern
        name: User name (optional, defaults to "User")
        room: Room name (optional, auto-generated if not provided)
        agentId: Agent ID to include in room name and metadata
        userRole: User role ("developer", "admin", "user", or "viewer") - used to determine if viewer mode should be enabled
    
    Returns:
        JSON with room name and JWT token
    """
    try:
        # If identity is provided, use it (especially important for viewer pattern detection)
        # Otherwise, generate one
        if identity is None:
            identity = f"user-{uuid.uuid4()}"
        else:
            logger.info(f"Token requested with provided identity: {identity}")
        
        # Detect viewer from identity pattern if userRole not provided
        if userRole is None and identity.startswith("viewer-"):
            userRole = "viewer"
            logger.info(f"Detected viewer from identity pattern: {identity}")
        
        if name is None:
            name = "User"

        if room is None:
            room_name = f"room-{uuid.uuid4().hex[:8]}"
        else:
            room_name = room

        if agentId:
            room_name = f"room-{agentId}-{uuid.uuid4().hex[:8]}"
            logger.info(f"Token generated with agentId: {agentId} for room: {room_name}")

        # Build room metadata with agentId and userRole
        
        room_metadata = {}
        if agentId:
            room_metadata["agentId"] = agentId
        if userRole:
            room_metadata["userRole"] = userRole
            room_metadata["role"] = userRole  # Also set "role" for backward compatibility
            logger.info(f"Token generated with userRole: {userRole} for room: {room_name}")
        
        if email:
            room_metadata["email"] = email
            logger.info(f"Token generated with email: {email}")
        if name:
            room_metadata["userName"] = name  # Use 'userName' to avoid conflict with token's 'name'
            logger.info(f"Token generated with userName: {name}")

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
        
        # Set room metadata if available
        if room_metadata:
            token.with_metadata(json.dumps(room_metadata))
        
        jwt = token.to_jwt()

        logger.info(f"Token generated for identity={identity}, room={room_name}, userRole={userRole or 'not specified'}")
        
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
    HINDI = "hindi"
    BENGALI = "bengali"
    MARATHI = "marathi"
    GUJARATI = "gujarati"
    KANNADA = "kannada"
    TAMIL = "tamil"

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
    user_role: Optional[str] = None  # User role: "developer", "admin", "user", or "viewer"
    is_viewer: bool = False  # Flag to indicate if user is a viewer
    user_email: Optional[str] = None  # ⭐ ADD THIS LINE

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
            # Fallbacks for sources that store body text in other fields
            body = payload.get("content", "").strip() or payload.get("text", "").strip() or payload.get("chunk", "").strip()
            
            if title and description:
                txt = f"{title}\n\n{description}"
            elif title:
                txt = title
            elif description:
                txt = description
            elif body:
                txt = body
            else:
                # Last-resort: try any other string-like payload fields
                other_strings = [
                    str(v).strip()
                    for v in payload.values()
                    if isinstance(v, str) and str(v).strip()
                ]
                if other_strings:
                    txt = other_strings[0]
                else:
                    logger.debug("[Qdrant KB] Skipping result with empty payload fields; keys present: %s", list(payload.keys()))
                    continue
            
            snippets.append(txt.strip())
        
        if not snippets:
            logger.info("[Qdrant KB] Matches returned but no usable payload fields (expected title/description/content/text/chunk)")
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
    
    def __init__(self, config=None, agent_id: Optional[str] = None, is_viewer: bool = False) -> None:
        if config is None:
            config = load_config(agent_id=agent_id, is_viewer=is_viewer)
        
        base_prompt = config.get("prompt", "")
        guardrails = config.get("guardrails", "")
        company_name = config.get("companyName", "")  # Will be empty for viewers (context isolation)
        company_profile = config.get("companyProfile", "")  # Will be empty for viewers (context isolation)
        
        configured_voice = config.get("voice")
        configured_language = config.get("language")
        configured_speed = config.get("speed", 1.0)
        
        # Normalize language to match voice - if voice is en-IN, language must be en-IN
        final_voice = configured_voice or "hi-IN-Chirp3-HD-Sulafat"
        if final_voice and "en-IN" in final_voice:
            configured_language = "en-IN"
        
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
            elif is_viewer:
                logger.info(f"[AcmevoiceAgent.__init__] VIEWER MODE: Company context excluded (context isolation)")
        else:
            logger.warning("[AcmevoiceAgent.__init__] WARNING: No prompt found in config!")
        
        logger.info(f"[AcmevoiceAgent.__init__] TTS Configuration:")
        logger.info(f"  - Voice: {configured_voice}")
        logger.info(f"  - Language: {configured_language}")
        logger.info(f"  - Speed: {configured_speed}")
        logger.info(f"  - Viewer Mode: {is_viewer}")
        
        # Only add knowledge base tool instructions and register tool if NOT a viewer
        if not is_viewer:
            instructions += "\n\nYou have access to a knowledge base search tool (search_knowledge_base). Use this tool whenever you need to find specific information, facts, or details from stored documents or knowledge that would help answer the user's question. The tool searches through available documents using semantic search to find the most relevant information. Use it proactively when users ask questions that might be answered by information in the knowledge base."
            logger.info("Initializing AcmevoiceAgent with HYBRID KB (Realtime API + Tool-based KB Search)")
            kb_tool = _create_kb_search_tool(agent_id)
            self._kb_tool = kb_tool
        else:
            logger.info("Initializing AcmevoiceAgent in VIEWER MODE - Knowledge base and product catalogue disabled")
            self._kb_tool = None
        
        self._agent_id = agent_id
        self._is_viewer = is_viewer
        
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
                voice_name=final_voice,
                language=configured_language or "hi-IN",
                speaking_rate=configured_speed,
                streaming=False,
            ),
            
            vad=silero.VAD.load(
                activation_threshold=1.2,
                min_silence_duration=1.1
            ),
        )
        
        if not is_viewer:
            logger.info("Knowledge base search tool created - will be registered when session starts")
        else:
            logger.info("VIEWER MODE: Knowledge base search tool disabled")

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
            
            elif lang_pref == Language.HINDI:
                chat_ctx.add_message(role="system", content="You should now respond in Hindi.")
                self.tts.voice_name = "hi-IN-Chirp3-HD-Sulafat"
                self.tts.language = "hi-IN"
                logger.info("Language switched to Hindi")
            
            elif lang_pref == Language.BENGALI:
                chat_ctx.add_message(role="system", content="You should now respond in Bengali.")
                self.tts.voice_name = "bn-IN-Chirp3-HD-Sulafat"
                self.tts.language = "bn-IN"
                logger.info("Language switched to Bengali")
            
            elif lang_pref == Language.MARATHI:
                chat_ctx.add_message(role="system", content="You should now respond in Marathi.")
                self.tts.voice_name = "mr-IN-Chirp3-HD-Autonoe"
                self.tts.language = "mr-IN"
                logger.info("Language switched to Marathi")
            
            elif lang_pref == Language.GUJARATI:
                chat_ctx.add_message(role="system", content="You should now respond in Gujarati.")
                self.tts.voice_name = "gu-IN-Chirp3-HD-Sulafat"
                self.tts.language = "gu-IN"
                logger.info("Language switched to Gujarati")
            
            elif lang_pref == Language.KANNADA:
                chat_ctx.add_message(role="system", content="You should now respond in Kannada.")
                self.tts.voice_name = "kn-IN-Wavenet-C"
                self.tts.language = "kn-IN"
                logger.info("Language switched to Kannada")
            
            elif lang_pref == Language.TAMIL:
                chat_ctx.add_message(role="system", content="You should now respond in Tamil.")
                self.tts.voice_name = "ta-IN-Chirp3-HD-Achernar"
                self.tts.language = "ta-IN"
                logger.info("Language switched to Tamil")
            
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
            
            # Check if user is a viewer from session userdata
            is_viewer = False
            if hasattr(self.session, 'userdata') and self.session.userdata:
                is_viewer = getattr(self.session.userdata, "is_viewer", False) or getattr(self, "_is_viewer", False)
                if is_viewer:
                    logger.info("[on_enter] VIEWER MODE: Knowledge base and product catalogue disabled")
                    logger.info("[on_enter] VIEWER MODE: Company context excluded via context isolation")
            
            # Only register KB tool if NOT a viewer
            if not is_viewer and hasattr(self, '_kb_tool') and self._kb_tool:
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
            elif is_viewer:
                logger.info("[on_enter] VIEWER MODE: Skipping KB tool registration")
            
            chat_ctx = self.chat_ctx.copy()
            
            agent_id = None
            if hasattr(self.session, 'userdata') and self.session.userdata:
                agent_id = getattr(self.session.userdata, "agentId", None)
            
            config = load_config(agent_id=agent_id, is_viewer=is_viewer)
            
            base_prompt = config.get("prompt", "")
            guardrails = config.get("guardrails", "")
            company_name = config.get("companyName", "")  # Will be empty for viewers (context isolation)
            company_profile = config.get("companyProfile", "")  # Will be empty for viewers (context isolation)
            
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
                elif is_viewer:
                    logger.info(f"[on_enter] VIEWER MODE: Company context excluded (context isolation)")
            else:
                logger.error("[on_enter] ERROR: No prompt found in config!")
            
            configured_voice = config.get("voice")
            configured_language = config.get("language")
            configured_speed = config.get("speed", 1.0)
            
            # CRITICAL FIX: Update TTS settings from fresh config BEFORE greeting
            # The config loaded in on_enter() is the source of truth (from database)
            # This ensures greeting uses correct voice, not the potentially stale one from __init__()
            final_voice = configured_voice or "hi-IN-Chirp3-HD-Sulafat"
            
            # Normalize language to match voice - if voice is en-IN, language must be en-IN
            if final_voice and "en-IN" in final_voice:
                final_language = "en-IN"
            elif configured_language:
                final_language = configured_language
            else:
                final_language = "hi-IN"
            
            final_speed = configured_speed or 1.0
            
            # Force update TTS properties - this must happen before greeting is sent
            # Update all properties to ensure they're synchronized
            old_voice = getattr(self.tts, 'voice_name', 'unknown')
            old_language = getattr(self.tts, 'language', 'unknown')
            old_speed = getattr(self.tts, 'speaking_rate', 'unknown')
            
            self.tts.voice_name = final_voice
            self.tts.language = final_language
            self.tts.speaking_rate = final_speed
            
            # Verify the update took effect
            if (old_voice != final_voice or old_language != final_language or old_speed != final_speed):
                logger.info(f"[on_enter] TTS settings changed: voice {old_voice} -> {final_voice}, language {old_language} -> {final_language}, speed {old_speed} -> {final_speed}")
            else:
                logger.info(f"[on_enter] TTS settings already correct: voice={final_voice}, language={final_language}, speed={final_speed}")
            
            # Double-check properties are set correctly before greeting
            logger.info(f"[on_enter] TTS instance properties verified: voice={self.tts.voice_name}, language={self.tts.language}, speed={self.tts.speaking_rate}")
            
            chat_ctx.items = [i for i in chat_ctx.items if i.role != "system"]
            
            chat_ctx.add_message(role="system", content=full_prompt)
            await self.update_chat_ctx(chat_ctx)
            logger.info("System prompt from agent configuration added to chat context")

            ud = self.session.userdata
            
            # Set language preference AFTER TTS is updated to avoid conflicts
            if configured_language and configured_language.startswith("ar"):
                ud.language_preference = Language.ARABIC
                logger.info(f"[on_enter] Initial language preference set to ARABIC (from config: {configured_language})")
                
            elif configured_language and configured_language.startswith("ja"):
                ud.language_preference = Language.JAPANESE
                logger.info(f"[on_enter] Initial language preference set to JAPANESE (from config: {configured_language})")
                
            elif configured_language and configured_language.startswith("hi"):
                ud.language_preference = Language.HINDI
                logger.info(f"[on_enter] Initial language preference set to HINDI (from config: {configured_language})")
                
            elif configured_language and configured_language.startswith("bn"):
                ud.language_preference = Language.BENGALI
                logger.info(f"[on_enter] Initial language preference set to BENGALI (from config: {configured_language})")
                
            elif configured_language and configured_language.startswith("mr"):
                ud.language_preference = Language.MARATHI
                logger.info(f"[on_enter] Initial language preference set to MARATHI (from config: {configured_language})")
                
            elif configured_language and configured_language.startswith("gu"):
                ud.language_preference = Language.GUJARATI
                logger.info(f"[on_enter] Initial language preference set to GUJARATI (from config: {configured_language})")
                
            elif configured_language and configured_language.startswith("kn"):
                ud.language_preference = Language.KANNADA
                logger.info(f"[on_enter] Initial language preference set to KANNADA (from config: {configured_language})")
                
            elif configured_language and configured_language.startswith("ta"):
                ud.language_preference = Language.TAMIL
                logger.info(f"[on_enter] Initial language preference set to TAMIL (from config: {configured_language})")
                
            elif configured_language and configured_language.startswith("en"):
                ud.language_preference = Language.ENGLISH
                logger.info(f"[on_enter] Initial language preference set to ENGLISH (from config: {configured_language})")
                
            else:
                ud.language_preference = Language.ENGLISH
                logger.warning(f"[on_enter] Unknown language in config: {configured_language}, defaulting to ENGLISH")
            
            # Final TTS verification before sending greeting
            logger.info(f"[on_enter] Final TTS check before greeting: voice={self.tts.voice_name}, language={self.tts.language}, speed={self.tts.speaking_rate}")

            base_greeting = config.get("greeting", "")
            greet = _build_greeting(greeting=base_greeting, company_name=company_name)
            
            # Send greeting with the correctly configured TTS settings
            await self.session.say(greet, allow_interruptions=True)
            logger.info(f"Greeting sent: {greet}")
            if company_name:
                logger.info(f"[on_enter] Greeting includes company name: {company_name}")
            elif is_viewer:
                logger.info(f"[on_enter] VIEWER MODE: Greeting without company name (context isolation)")
            
            chat_ctx.add_message(role="assistant", content=greet)
            await self.update_chat_ctx(chat_ctx)

            pid = getattr(self.session.userdata, "participant_id", None)
            logger.info(f"[GREETING] participant_id={pid}, language_preference={ud.language_preference.value}, is_viewer={is_viewer}")

            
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

            # Check if user is a viewer - if so, skip knowledge base entirely
            is_viewer = getattr(ud, "is_viewer", False) or getattr(self, "_is_viewer", False)
            
            if is_viewer:
                logger.info(f"[KB Pipeline] VIEWER MODE: Skipping knowledge base search - responding from prompt only")
            else:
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

            elif lang_code.startswith("hi") and ud.language_preference != Language.HINDI:
                # Detect Hindi characters (Devanagari script)
                if any('\u0900' <= char <= '\u097F' for char in transcript_text):
                    logger.info("[Language] Switching to HINDI")
                    
                    ud.language_switch_lock = True
                    ud.language_preference = Language.HINDI
                    await self._set_language_directive(Language.HINDI)
                    await self.session.say("ठीक है, अब मैं हिंदी में बात करूंगा।", allow_interruptions=True)
                    await asyncio.sleep(1)
                    ud.language_switch_lock = False

            elif lang_code.startswith("bn") and ud.language_preference != Language.BENGALI:
                # Detect Bengali characters
                if any('\u0980' <= char <= '\u09FF' for char in transcript_text):
                    logger.info("[Language] Switching to BENGALI")
                    
                    ud.language_switch_lock = True
                    ud.language_preference = Language.BENGALI
                    await self._set_language_directive(Language.BENGALI)
                    await self.session.say("ঠিক আছে, এখন আমি বাংলায় কথা বলব।", allow_interruptions=True)
                    await asyncio.sleep(1)
                    ud.language_switch_lock = False

            elif lang_code.startswith("mr") and ud.language_preference != Language.MARATHI:
                # Detect Marathi characters (Devanagari script)
                if any('\u0900' <= char <= '\u097F' for char in transcript_text):
                    logger.info("[Language] Switching to MARATHI")
                    
                    ud.language_switch_lock = True
                    ud.language_preference = Language.MARATHI
                    await self._set_language_directive(Language.MARATHI)
                    await self.session.say("ठीक आहे, आता मी मराठीत बोलतो.", allow_interruptions=True)
                    await asyncio.sleep(1)
                    ud.language_switch_lock = False

            elif lang_code.startswith("gu") and ud.language_preference != Language.GUJARATI:
                # Detect Gujarati characters
                if any('\u0A80' <= char <= '\u0AFF' for char in transcript_text):
                    logger.info("[Language] Switching to GUJARATI")
                    
                    ud.language_switch_lock = True
                    ud.language_preference = Language.GUJARATI
                    await self._set_language_directive(Language.GUJARATI)
                    await self.session.say("ઠીક છે, હવે હું ગુજરાતીમાં બોલીશ.", allow_interruptions=True)
                    await asyncio.sleep(1)
                    ud.language_switch_lock = False

            elif lang_code.startswith("kn") and ud.language_preference != Language.KANNADA:
                # Detect Kannada characters
                if any('\u0C80' <= char <= '\u0CFF' for char in transcript_text):
                    logger.info("[Language] Switching to KANNADA")
                    
                    ud.language_switch_lock = True
                    ud.language_preference = Language.KANNADA
                    await self._set_language_directive(Language.KANNADA)
                    await self.session.say("ಸರಿ, ಈಗ ನಾನು ಕನ್ನಡದಲ್ಲಿ ಮಾತನಾಡುತ್ತೇನೆ.", allow_interruptions=True)
                    await asyncio.sleep(1)
                    ud.language_switch_lock = False

            elif lang_code.startswith("ta") and ud.language_preference != Language.TAMIL:
                # Detect Tamil characters
                if any('\u0B80' <= char <= '\u0BFF' for char in transcript_text):
                    logger.info("[Language] Switching to TAMIL")
                    
                    ud.language_switch_lock = True
                    ud.language_preference = Language.TAMIL
                    await self._set_language_directive(Language.TAMIL)
                    await self.session.say("சரி, இப்போது தமிழில் தொடர்கிறேன்.", allow_interruptions=True)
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

# def save_session_to_mongo(session, room_name: str) -> Optional[str]:
#     try:
#         with MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000) as client:
#             db = client[DB_NAME]
#             collection = db[MONGO_COLLECTION]

#             started_iso = (session.userdata.started_at_dt.isoformat(timespec="seconds").replace("+00:00", "Z")
#                            if session.userdata.started_at_dt else _now_iso_utc())
#             ended_iso = _now_iso_utc()

#             try:
#                 duration_seconds = int(
#                     (datetime.fromisoformat(ended_iso.replace("Z","+00:00")) -
#                      datetime.fromisoformat(started_iso.replace("Z","+00:00"))).total_seconds()
#                 )
#             except Exception:
#                 duration_seconds = 0

#             participant = session.userdata.participant or {}
#             participant_id = session.userdata.participant_id or participant.get("participant_id") or str(uuid.uuid4())

#             doc = {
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
#             logger.info(f"[Mongo] Session data successfully saved to MongoDB!")
#             logger.info(f"[Mongo] Database: {DB_NAME}, Collection: {MONGO_COLLECTION}")
#             logger.info(f"[Mongo] Document ID: {res.inserted_id}")
#             logger.info(f"[Mongo] Participant ID: {participant_id}, Room: {room_name}")
#             return str(res.inserted_id)
#     except Exception as e:
#         logger.error(f"[Mongo] Failed to save session: {e}")
#         return None
# Add this function after the MongoDB configuration section, before the load_config function
def save_session_to_mongo(session, room_name: str, user_identity: str, start_time: datetime) -> str:
    """
    Save the agent session conversation history to MongoDB.
    
    Args:
        session: The AgentSession object containing conversation history
        room_name: The LiveKit room name
        user_identity: The user's identity from the token
        start_time: When the session started
    
    Returns:
        The MongoDB document ID as a string
    """
    try:
        logger.info(f"🔧 Attempting MongoDB save to {DB_NAME}.{MONGO_COLLECTION}")
        
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        collection = db[MONGO_COLLECTION]
        
        # Get conversation history from your session
        transcript = _build_transcript_from_history(session)
        
        # Calculate session duration
        end_time = datetime.now(timezone.utc)
        duration_seconds = int((end_time - start_time).total_seconds())

        user_email = getattr(session.userdata, "user_email", None) if hasattr(session, 'userdata') else None
        user_name = getattr(session.userdata, "user_name", None) if hasattr(session, 'userdata') else None
        
        # Create document to save
        doc = {
            "session_id": str(uuid.uuid4()),
            "room_name": room_name,
            "user_identity": user_identity,
            "conversation": transcript,
            "started_at": start_time.isoformat(),
            "ended_at": end_time.isoformat(),
            "duration_seconds": duration_seconds,
            "duration_hms": _hms(duration_seconds),
            "message_count": len(transcript),
            "timestamp": _now_iso_utc(),
            # Add agent ID if available
            "agent_id": getattr(session.userdata, "agentId", None) if hasattr(session, 'userdata') else None,
            # Add user role if available
            "user_role": getattr(session.userdata, "user_role", None) if hasattr(session, 'userdata') else None,
            # Add viewer flag if available
            "is_viewer": getattr(session.userdata, "is_viewer", False) if hasattr(session, 'userdata') else False,
            # Add language preference
            "language_preference": (
                session.userdata.language_preference.value
                if hasattr(session, 'userdata') and hasattr(session.userdata, 'language_preference') else None
            ),
            "user_email": user_email,
            "user_name": user_name,
        }
        
        # Insert into MongoDB
        result = collection.insert_one(doc)
        client.close()
        
        logger.info(f"✅ Session saved to MongoDB!")
        logger.info(f"✅ Document ID: {result.inserted_id}")
        logger.info(f"✅ Messages saved: {len(transcript)}")
        logger.info(f"✅ Duration: {_hms(duration_seconds)}")
        if user_email:
            logger.info(f"✅ User email: {user_email}")
        if user_name:
            logger.info(f"✅ User name: {user_name}")
        
        return str(result.inserted_id)
        
    except Exception as e:
        logger.error(f"❌ Failed to save session to MongoDB: {e}", exc_info=True)
        return None


async def entrypoint(ctx: JobContext):
    try:
        logger.info("Connecting to room...")
        await ctx.connect()
        logger.info("Connected to room successfully")

        session_start_time = datetime.now(timezone.utc)
        logger.info(f"⏰ Session start time: {session_start_time}")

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
        # Store identity early to avoid later lookups failing
        session.userdata.user_identity = snap.get("identity") or getattr(participant, "identity", "unknown")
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
        
        # Extract user role from room metadata (always check, even if agentId was found from room name)
        # user_role = None
        # is_viewer = False
        # user_email = None  
        # user_name = None  
        
        # Check room metadata
        # if ctx.room:
        #     logger.info(f"[ROLE DETECTION] Checking room metadata - has metadata attr: {hasattr(ctx.room, 'metadata')}")
        #     if hasattr(ctx.room, 'metadata') and ctx.room.metadata:
        #         logger.info(f"[ROLE DETECTION] Room metadata exists: {type(ctx.room.metadata)}, value: {str(ctx.room.metadata)[:200]}")
        #         try:
        #             import json
        #             metadata = json.loads(ctx.room.metadata) if isinstance(ctx.room.metadata, str) else ctx.room.metadata
        #             logger.info(f"[ROLE DETECTION] Parsed metadata type: {type(metadata)}, content: {metadata}")
        #             if isinstance(metadata, dict):
        #                 # Only get agentId from metadata if not already found
        #                 if not agent_id:
        #                     agent_id = metadata.get("agentId")
        #                     if agent_id:
        #                         logger.info(f"Extracted agentId from room metadata: {agent_id}")
        #                 # Always check for userRole in metadata
        #                 user_role = metadata.get("userRole") or metadata.get("role")
        #                 if user_role == "viewer":
        #                     is_viewer = True
        #                 if user_role:
        #                     logger.info(f"Extracted userRole from room metadata: {user_role} (is_viewer={is_viewer})")
        #                 else:
        #                     logger.info(f"[ROLE DETECTION] No userRole found in room metadata. Keys: {list(metadata.keys())}")
        #         except Exception as e:
        #             logger.warning(f"Could not parse room metadata: {e}", exc_info=True)
        #     else:
        #         logger.info(f"[ROLE DETECTION] Room metadata is None or doesn't exist")
        # Extract user role, email, and name from participant metadata (token sets this)
        user_role = None
        is_viewer = False
        user_email = None
        user_name = None

        participant_metadata_raw = getattr(participant, "metadata", None) or snap.get("metadata")
        participant_metadata = {}
        if participant_metadata_raw:
            try:
                participant_metadata = (
                    json.loads(participant_metadata_raw)
                    if isinstance(participant_metadata_raw, str)
                    else dict(participant_metadata_raw)
                )
            except Exception as e:
                logger.warning(f"Could not parse participant metadata: {e}", exc_info=True)

        if isinstance(participant_metadata, dict):
            # Only get agentId from metadata if not already found
            if not agent_id:
                agent_id = participant_metadata.get("agentId")
                if agent_id:
                    logger.info(f"Extracted agentId from participant metadata: {agent_id}")

            user_role = participant_metadata.get("userRole") or participant_metadata.get("role")
            if isinstance(user_role, str):
                normalized_role = user_role.strip().lower()
                if normalized_role in ("visitor/viewer", "viewer/visitor"):
                    normalized_role = "viewer"
                if normalized_role == "visitor":
                    normalized_role = "viewer"
                user_role = normalized_role
            is_viewer = user_role == "viewer"
            if user_role:
                logger.info(f"Extracted userRole from participant metadata: {user_role} (is_viewer={is_viewer})")
            else:
                logger.info(f"[ROLE DETECTION] No userRole found in participant metadata.")

            user_email = participant_metadata.get("email") or snap.get("attributes", {}).get("email")
            user_name = participant_metadata.get("userName") or participant_metadata.get("name")

            if user_email:
                logger.info(f"[USER INFO] Extracted email from participant metadata: {user_email}")
            if user_name:
                logger.info(f"[USER INFO] Extracted name from participant metadata: {user_name}")

        # Fallback: if agentId still missing, try room metadata just for agentId
        if not agent_id and ctx.room and hasattr(ctx.room, "metadata") and ctx.room.metadata:
            try:
                room_metadata = json.loads(ctx.room.metadata) if isinstance(ctx.room.metadata, str) else ctx.room.metadata
                if isinstance(room_metadata, dict):
                    agent_id = room_metadata.get("agentId") or agent_id
            except Exception as e:
                logger.warning(f"Could not parse room metadata for agentId fallback: {e}", exc_info=True)

        # Check participant identity (e.g., "viewer-{uuid}" pattern) - PRIMARY METHOD
        if hasattr(participant, 'identity') and participant.identity:
            identity = participant.identity
            logger.info(f"[ROLE DETECTION] Checking participant identity: {identity}")
            if identity.startswith("viewer-") or identity == "viewer" or identity.startswith("visitor-") or identity == "visitor":
                user_role = "viewer"
                is_viewer = True
                logger.info(f"[ROLE DETECTION] ✅ Detected viewer from participant identity: {identity} (is_viewer={is_viewer})")
            else:
                logger.info(f"[ROLE DETECTION] Participant identity does not match viewer pattern: {identity}")
        
        # Also check participant attributes for userRole (fallback)
        if not user_role and hasattr(participant, 'attributes') and participant.attributes:
            logger.info(f"[ROLE DETECTION] Checking participant attributes: {participant.attributes}")
            try:
                user_role = participant.attributes.get("userRole") or participant.attributes.get("role")
                if isinstance(user_role, str):
                    normalized_role = user_role.strip().lower()
                    if normalized_role in ("visitor/viewer", "viewer/visitor"):
                        normalized_role = "viewer"
                    if normalized_role == "visitor":
                        normalized_role = "viewer"
                    user_role = normalized_role
                if user_role == "viewer":
                    is_viewer = True
                if user_role:
                    logger.info(f"Extracted userRole from participant attributes: {user_role} (is_viewer={is_viewer})")
            except Exception as e:
                logger.debug(f"Could not parse participant attributes: {e}")
        
        if not user_role:
            logger.info(f"[ROLE DETECTION] No userRole detected - defaulting to non-viewer mode")
        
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
        
        # Store user role and viewer flag in session userdata
        if user_role:
            session.userdata.user_role = user_role
        session.userdata.is_viewer = is_viewer

        if user_email:
            session.userdata.user_email = user_email
            logger.info(f"[SESSION] Stored user_email in session: {user_email}")
        if user_name:
            session.userdata.user_name = user_name
            logger.info(f"[SESSION] Stored user_name in session: {user_name}")

        
        logger.info(f"[ENTRYPOINT] Loading configuration for agentId: {agent_id}")
        logger.info(f"[ENTRYPOINT] User role: {user_role or 'unknown'}, Viewer mode: {is_viewer}")
        current_config = load_config(agent_id=agent_id, is_viewer=is_viewer)
        
        logger.info(f"[ENTRYPOINT] Configuration loaded successfully:")
        logger.info(f"  - Language: {current_config.get('language', 'N/A')}")
        logger.info(f"  - Voice: {current_config.get('voice', 'N/A')}")
        logger.info(f"  - Speed: {current_config.get('speed', 'N/A')}")
        logger.info(f"  - Temperature: {current_config.get('temperature', 'N/A')}")
        logger.info(f"  - Has prompt: {'Yes' if current_config.get('prompt') else 'No'}")
        logger.info(f"  - Has greeting: {'Yes' if current_config.get('greeting') else 'No'}")
        logger.info(f"  - Viewer mode: {is_viewer}")

        
        await session.start(
            agent=AcmevoiceAgent(config=current_config, agent_id=agent_id, is_viewer=is_viewer),
            room=ctx.room,
            room_input_options=RoomInputOptions(
                noise_cancellation=noise_cancellation.BVCTelephony(),
            ),
        )
        session_saved = False
        async def shutdown_hook(reason: str = "session_ended"):
            """Called when the session ends - saves conversation to MongoDB"""
            nonlocal session_saved

            if session_saved:
                logger.info(f"[shutdown_hook] Session already saved (reason={reason})")
                return

            logger.info(f"\U0001f50c Session ending, reason: {reason}")
            try:
                # Get user identity from stored participant snapshot or live participant
                user_identity = getattr(session.userdata, "user_identity", None) or "unknown"
                if user_identity == "unknown" and hasattr(participant, "identity"):
                    user_identity = getattr(participant, "identity", "unknown")
                
                # Get room name
                room_name = ctx.room.name if ctx.room else "unknown-room"
                
                # Save to MongoDB
                doc_id = save_session_to_mongo(
                    session=session,
                    room_name=room_name,
                    user_identity=user_identity,
                    start_time=session_start_time
                )
                
                if doc_id:
                    logger.info(f"\u2705 Successfully saved session to MongoDB: {doc_id}")
                else:
                    logger.warning("\u26a0\ufe0f Session save returned None")
                session_saved = True
                    
            except Exception as e:
                logger.error(f"\u274c Error in shutdown hook: {e}")
        # Register the shutdown callback
        # Note: LiveKit JobContext might not have add_shutdown_callback method
        # We'll use a different approach for error handling
        logger.info("📝 Session tracking initialized - will save on disconnect")
        if hasattr(ctx, "add_shutdown_callback"):
            try:
                ctx.add_shutdown_callback(lambda: asyncio.create_task(shutdown_hook("ctx_shutdown")))
                logger.info("Registered shutdown hook with JobContext")
            except Exception as e:
                logger.warning(f"Could not register shutdown hook on JobContext: {e}")
        try:
            await background_audio.start(room=ctx.room, agent_session=session)
            logger.info("Background audio started")
        except Exception as e:
            logger.warning(f"Failed to start background audio: {e}")
        
        try:
            while ctx.room is not None and not getattr(ctx.room, "is_closed", False):
                # If no remote participants remain, close the room to trigger cleanup/save
                if hasattr(ctx.room, "remote_participants"):
                    rem_participants = getattr(ctx.room, "remote_participants", {})
                    if isinstance(rem_participants, dict) and len(rem_participants) == 0:
                        logger.info("No remote participants remain; closing room to flush session save.")
                        try:
                            await shutdown_hook("no_remote_participants")
                        except Exception as e:
                            logger.warning(f"shutdown_hook failed during participant drain: {e}")
                        try:
                            if hasattr(ctx.room, "disconnect"):
                                await ctx.room.disconnect()
                            elif hasattr(ctx.room, "close"):
                                await ctx.room.close()
                        except Exception as e:
                            logger.warning(f"Failed to close room after participant drain: {e}")
                        break
                await asyncio.sleep(1)
        finally:
            try:
                logger.info("🔄 Final cleanup - saving session to MongoDB...")
                # Get user identity
                user_identity = getattr(session.userdata, "user_identity", None) or "unknown"
                if user_identity == "unknown" and hasattr(participant, "identity"):
                    user_identity = getattr(participant, "identity", "unknown")
                
                # Save session data (only if not already saved)
                if not session_saved:
                    room_name = ctx.room.name if ctx.room else "unknown-room"
                    doc_id = save_session_to_mongo(
                        session=session,
                        room_name=room_name,
                        user_identity=user_identity,
                        start_time=session_start_time
                    )
                    
                    if doc_id:
                        logger.info(f"\u2705 Session successfully saved with ID: {doc_id}")
                        session_saved = True
                    else:
                        logger.warning("\u26a0\ufe0f Session save returned None")
            except Exception as e:
                logger.error(f"[Mongo] Failed to save session: {e}", exc_info=True)
            try:
                await background_audio.aclose()
                logger.info("Background audio stopped")
            except Exception as e:
                logger.warning(f"Error stopping background audio: {e}")
            try:
                await session.aclose()
                logger.info("Agent session closed")
            except Exception as e:
                logger.warning(f"Error closing session: {e}")
                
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
