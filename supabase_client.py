"""
Supabase client configuration for SIG-TE Backend
"""
from supabase import create_client, Client
from src.config import Config
import logging

logger = logging.getLogger(__name__)

class SupabaseClient:
    """Singleton Supabase client wrapper"""
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SupabaseClient, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Supabase client"""
        try:
            Config.validate_config()
            
            self._client = create_client(
                Config.SUPABASE_URL,
                Config.SUPABASE_KEY
            )
            
            logger.info("Supabase client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {str(e)}")
            raise
    
    @property
    def client(self) -> Client:
        """Get Supabase client instance"""
        if self._client is None:
            self._initialize_client()
        return self._client
    
    def get_service_client(self) -> Client:
        """Get Supabase client with service role key for admin operations"""
        try:
            return create_client(
                Config.SUPABASE_URL,
                Config.SUPABASE_SERVICE_KEY
            )
        except Exception as e:
            logger.error(f"Failed to create service client: {str(e)}")
            raise

# Global Supabase client instance
supabase_client = SupabaseClient()

def get_supabase() -> Client:
    """Get Supabase client instance"""
    return supabase_client.client

def get_service_supabase() -> Client:
    """Get Supabase service client for admin operations"""
    return supabase_client.get_service_client()

