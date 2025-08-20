"""
Base model classes for SIG-TE Supabase integration
"""
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
import uuid
import logging
from src.supabase_client import get_supabase, get_service_supabase

logger = logging.getLogger(__name__)

class BaseModel:
    """Base model class for Supabase operations"""
    
    table_name: str = None
    
    def __init__(self, **kwargs):
        """Initialize model with data"""
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    @classmethod
    def get_supabase(cls):
        """Get Supabase client"""
        return get_supabase()
    
    @classmethod
    def get_service_supabase(cls):
        """Get Supabase service client"""
        return get_service_supabase()
    
    @classmethod
    def find_all(cls, filters: Optional[Dict] = None, order_by: Optional[str] = None, 
                 limit: Optional[int] = None, offset: Optional[int] = None) -> List[Dict]:
        """Find all records with optional filters"""
        try:
            query = cls.get_supabase().table(cls.table_name).select("*")
            
            if filters:
                for key, value in filters.items():
                    if isinstance(value, list):
                        query = query.in_(key, value)
                    else:
                        query = query.eq(key, value)
            
            if order_by:
                query = query.order(order_by)
            
            if limit:
                query = query.limit(limit)
            
            if offset:
                query = query.offset(offset)
            
            response = query.execute()
            return response.data
            
        except Exception as e:
            logger.error(f"Error finding records in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def find_by_id(cls, record_id: str) -> Optional[Dict]:
        """Find record by ID"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("*").eq("id", record_id).execute()
            return response.data[0] if response.data else None
            
        except Exception as e:
            logger.error(f"Error finding record by ID in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def create(cls, data: Dict) -> Dict:
        """Create new record"""
        try:
            # Add ID if not provided
            if 'id' not in data:
                data['id'] = str(uuid.uuid4())
            
            response = cls.get_supabase().table(cls.table_name).insert(data).execute()
            return response.data[0] if response.data else None
            
        except Exception as e:
            logger.error(f"Error creating record in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def update(cls, record_id: str, data: Dict) -> Dict:
        """Update record by ID"""
        try:
            # Remove ID from update data if present
            update_data = {k: v for k, v in data.items() if k != 'id'}
            
            response = cls.get_supabase().table(cls.table_name).update(update_data).eq("id", record_id).execute()
            return response.data[0] if response.data else None
            
        except Exception as e:
            logger.error(f"Error updating record in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def delete(cls, record_id: str) -> bool:
        """Delete record by ID"""
        try:
            response = cls.get_supabase().table(cls.table_name).delete().eq("id", record_id).execute()
            return len(response.data) > 0
            
        except Exception as e:
            logger.error(f"Error deleting record in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def count(cls, filters: Optional[Dict] = None) -> int:
        """Count records with optional filters"""
        try:
            query = cls.get_supabase().table(cls.table_name).select("id", count="exact")
            
            if filters:
                for key, value in filters.items():
                    if isinstance(value, list):
                        query = query.in_(key, value)
                    else:
                        query = query.eq(key, value)
            
            response = query.execute()
            return response.count
            
        except Exception as e:
            logger.error(f"Error counting records in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def exists(cls, filters: Dict) -> bool:
        """Check if record exists with given filters"""
        try:
            query = cls.get_supabase().table(cls.table_name).select("id").limit(1)
            
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.execute()
            return len(response.data) > 0
            
        except Exception as e:
            logger.error(f"Error checking existence in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def bulk_create(cls, data_list: List[Dict]) -> List[Dict]:
        """Create multiple records"""
        try:
            # Add IDs if not provided
            for data in data_list:
                if 'id' not in data:
                    data['id'] = str(uuid.uuid4())
            
            response = cls.get_supabase().table(cls.table_name).insert(data_list).execute()
            return response.data
            
        except Exception as e:
            logger.error(f"Error bulk creating records in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def bulk_update(cls, updates: List[Dict]) -> List[Dict]:
        """Update multiple records"""
        try:
            response = cls.get_supabase().table(cls.table_name).upsert(updates).execute()
            return response.data
            
        except Exception as e:
            logger.error(f"Error bulk updating records in {cls.table_name}: {str(e)}")
            raise
    
    @classmethod
    def execute_rpc(cls, function_name: str, params: Optional[Dict] = None) -> Any:
        """Execute Supabase RPC function"""
        try:
            if params:
                response = cls.get_supabase().rpc(function_name, params).execute()
            else:
                response = cls.get_supabase().rpc(function_name).execute()
            
            return response.data
            
        except Exception as e:
            logger.error(f"Error executing RPC {function_name}: {str(e)}")
            raise
    
    def to_dict(self) -> Dict:
        """Convert model instance to dictionary"""
        return {
            key: value for key, value in self.__dict__.items() 
            if not key.startswith('_')
        }
    
    def save(self) -> Dict:
        """Save model instance (create or update)"""
        data = self.to_dict()
        
        if hasattr(self, 'id') and self.id:
            return self.update(self.id, data)
        else:
            return self.create(data)

class TimestampMixin:
    """Mixin for models with timestamp fields"""
    
    @property
    def created_at(self) -> Optional[datetime]:
        """Get created_at timestamp"""
        return getattr(self, '_created_at', None)
    
    @created_at.setter
    def created_at(self, value: Union[str, datetime]):
        """Set created_at timestamp"""
        if isinstance(value, str):
            self._created_at = datetime.fromisoformat(value.replace('Z', '+00:00'))
        else:
            self._created_at = value
    
    @property
    def updated_at(self) -> Optional[datetime]:
        """Get updated_at timestamp"""
        return getattr(self, '_updated_at', None)
    
    @updated_at.setter
    def updated_at(self, value: Union[str, datetime]):
        """Set updated_at timestamp"""
        if isinstance(value, str):
            self._updated_at = datetime.fromisoformat(value.replace('Z', '+00:00'))
        else:
            self._updated_at = value

