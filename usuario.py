"""
Usuario model for SIG-TE
"""
from typing import Dict, List, Optional
import re
from src.models.base import BaseModel, TimestampMixin

class Usuario(BaseModel, TimestampMixin):
    """Usuario model class"""
    
    table_name = "usuarios"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Set timestamp properties
        if 'created_at' in kwargs:
            self.created_at = kwargs['created_at']
        if 'updated_at' in kwargs:
            self.updated_at = kwargs['updated_at']
    
    @classmethod
    def find_by_email(cls, email: str) -> Optional[Dict]:
        """Find usuario by email"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("*").eq("email", email).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error finding usuario by email: {str(e)}")
    
    @classmethod
    def find_by_celular(cls, celular: str) -> Optional[Dict]:
        """Find usuario by celular"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("*").eq("celular", celular).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error finding usuario by celular: {str(e)}")
    
    @classmethod
    def find_by_escola(cls, escola_id: str, tipo_usuario: Optional[str] = None) -> List[Dict]:
        """Find usuarios by escola"""
        filters = {"escola_id": escola_id}
        if tipo_usuario:
            filters["tipo_usuario"] = tipo_usuario
        
        return cls.find_all(filters=filters)
    
    @classmethod
    def find_monitores(cls, escola_id: Optional[str] = None) -> List[Dict]:
        """Find all monitores"""
        filters = {"tipo_usuario": "MONITOR", "status": "ATIVO"}
        if escola_id:
            filters["escola_id"] = escola_id
        
        return cls.find_all(filters=filters)
    
    @classmethod
    def find_secretarios(cls, escola_id: Optional[str] = None) -> List[Dict]:
        """Find all secretarios"""
        filters = {"tipo_usuario": "SECRETARIO", "status": "ATIVO"}
        if escola_id:
            filters["escola_id"] = escola_id
        
        return cls.find_all(filters=filters)
    
    @classmethod
    def get_with_escola(cls, usuario_id: str) -> Optional[Dict]:
        """Get usuario with escola information"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("""
                *,
                escolas (
                    id,
                    nome_escola,
                    endereco,
                    telefone,
                    email
                )
            """).eq("id", usuario_id).execute()
            
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error getting usuario with escola: {str(e)}")
    
    @classmethod
    def get_monitor_with_rotas(cls, monitor_id: str) -> Optional[Dict]:
        """Get monitor with assigned rotas"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("""
                *,
                rotas (
                    id,
                    codigo_rota,
                    nome_rota,
                    turno,
                    vagas_totais,
                    status,
                    escolas (
                        nome_escola
                    ),
                    veiculos (
                        placa,
                        modelo,
                        capacidade_total
                    )
                )
            """).eq("id", monitor_id).eq("tipo_usuario", "MONITOR").execute()
            
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error getting monitor with rotas: {str(e)}")
    
    @classmethod
    def authenticate(cls, email: str, password: str) -> Optional[Dict]:
        """Authenticate usuario (simplified - in real app use Supabase Auth)"""
        # Note: This is a simplified authentication
        # In a real application, you would use Supabase Auth
        usuario = cls.find_by_email(email)
        
        if usuario and usuario.get('status') == 'ATIVO':
            # In real implementation, verify password hash
            return usuario
        
        return None
    
    @classmethod
    def validate_usuario_data(cls, data: Dict) -> Dict:
        """Validate usuario data before create/update"""
        errors = {}
        
        # Required fields
        required_fields = ['nome_completo', 'email', 'celular', 'tipo_usuario']
        for field in required_fields:
            if not data.get(field):
                errors[field] = f"{field} é obrigatório"
        
        # Validate email format
        if 'email' in data and data['email']:
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, data['email']):
                errors['email'] = "Formato de email inválido"
            else:
                # Check email uniqueness
                existing = cls.find_by_email(data['email'])
                if existing and existing.get('id') != data.get('id'):
                    errors['email'] = "Email já está em uso"
        
        # Validate celular format
        if 'celular' in data and data['celular']:
            # Remove non-digits
            celular_digits = re.sub(r'\D', '', data['celular'])
            if len(celular_digits) < 10 or len(celular_digits) > 13:
                errors['celular'] = "Celular deve ter entre 10 e 13 dígitos"
            else:
                # Check celular uniqueness
                existing = cls.find_by_celular(data['celular'])
                if existing and existing.get('id') != data.get('id'):
                    errors['celular'] = "Celular já está em uso"
        
        # Validate tipo_usuario
        if 'tipo_usuario' in data and data['tipo_usuario'] not in ['MONITOR', 'SECRETARIO']:
            errors['tipo_usuario'] = "Tipo de usuário deve ser MONITOR ou SECRETARIO"
        
        # Validate status
        if 'status' in data and data['status'] not in ['ATIVO', 'INATIVO']:
            errors['status'] = "Status deve ser ATIVO ou INATIVO"
        
        # Validate escola_id if provided
        if 'escola_id' in data and data['escola_id']:
            from src.models.escola import Escola
            escola = Escola.find_by_id(data['escola_id'])
            if not escola:
                errors['escola_id'] = "Escola não encontrada"
        
        return errors
    
    @classmethod
    def create_with_validation(cls, data: Dict) -> Dict:
        """Create usuario with validation"""
        errors = cls.validate_usuario_data(data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        # Set default values
        if 'status' not in data:
            data['status'] = 'ATIVO'
        
        # Normalize celular (remove non-digits and format)
        if 'celular' in data:
            data['celular'] = re.sub(r'\D', '', data['celular'])
        
        return cls.create(data)
    
    @classmethod
    def update_with_validation(cls, usuario_id: str, data: Dict) -> Dict:
        """Update usuario with validation"""
        # Get current data for validation
        current_data = cls.find_by_id(usuario_id)
        if not current_data:
            raise ValueError("Usuário não encontrado")
        
        # Merge data for validation
        validation_data = {**current_data, **data, 'id': usuario_id}
        errors = cls.validate_usuario_data(validation_data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        # Normalize celular if provided
        if 'celular' in data:
            data['celular'] = re.sub(r'\D', '', data['celular'])
        
        return cls.update(usuario_id, data)
    
    @classmethod
    def get_dashboard_stats(cls, usuario_id: str) -> Dict:
        """Get dashboard statistics for usuario"""
        try:
            usuario = cls.find_by_id(usuario_id)
            if not usuario:
                raise ValueError("Usuário não encontrado")
            
            stats = {
                'tipo_usuario': usuario['tipo_usuario'],
                'escola_id': usuario.get('escola_id')
            }
            
            if usuario['tipo_usuario'] == 'MONITOR':
                # Get monitor-specific stats
                rotas_response = cls.get_supabase().table("rotas").select("id", count="exact").eq("monitor_id", usuario_id).execute()
                stats['total_rotas'] = rotas_response.count
                
                # Get today's attendance count
                from datetime import date
                today = date.today().isoformat()
                frequencia_response = cls.get_supabase().table("frequencia").select("id", count="exact").eq("monitor_id", usuario_id).eq("data_frequencia", today).execute()
                stats['registros_hoje'] = frequencia_response.count
                
            elif usuario['tipo_usuario'] == 'SECRETARIO':
                # Get secretario-specific stats
                escola_id = usuario.get('escola_id')
                if escola_id:
                    # Count rotas da escola
                    rotas_response = cls.get_supabase().table("rotas").select("id", count="exact").eq("escola_id", escola_id).execute()
                    stats['total_rotas'] = rotas_response.count
                    
                    # Count usuarios da escola
                    usuarios_response = cls.get_supabase().table("usuarios").select("id", count="exact").eq("escola_id", escola_id).execute()
                    stats['total_usuarios'] = usuarios_response.count
            
            return stats
            
        except Exception as e:
            raise Exception(f"Error getting dashboard stats: {str(e)}")
    
    @classmethod
    def change_status(cls, usuario_id: str, new_status: str) -> Dict:
        """Change usuario status"""
        if new_status not in ['ATIVO', 'INATIVO']:
            raise ValueError("Status deve ser ATIVO ou INATIVO")
        
        return cls.update(usuario_id, {'status': new_status})

