"""
Escola model for SIG-TE
"""
from typing import Dict, List, Optional
from src.models.base import BaseModel, TimestampMixin

class Escola(BaseModel, TimestampMixin):
    """Escola model class"""
    
    table_name = "escolas"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Set timestamp properties
        if 'created_at' in kwargs:
            self.created_at = kwargs['created_at']
        if 'updated_at' in kwargs:
            self.updated_at = kwargs['updated_at']
    
    @classmethod
    def find_by_nome(cls, nome_escola: str) -> Optional[Dict]:
        """Find escola by name"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("*").eq("nome_escola", nome_escola).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error finding escola by name: {str(e)}")
    
    @classmethod
    def find_active(cls) -> List[Dict]:
        """Find all active escolas"""
        return cls.find_all(filters={"status": "ATIVO"})
    
    @classmethod
    def get_with_usuarios(cls, escola_id: str) -> Optional[Dict]:
        """Get escola with related usuarios"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("""
                *,
                usuarios (
                    id,
                    nome_completo,
                    email,
                    celular,
                    tipo_usuario,
                    status
                )
            """).eq("id", escola_id).execute()
            
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error getting escola with usuarios: {str(e)}")
    
    @classmethod
    def get_with_rotas(cls, escola_id: str) -> Optional[Dict]:
        """Get escola with related rotas"""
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
                    veiculos (
                        placa,
                        modelo,
                        capacidade_total
                    ),
                    usuarios (
                        nome_completo,
                        celular
                    )
                )
            """).eq("id", escola_id).execute()
            
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error getting escola with rotas: {str(e)}")
    
    @classmethod
    def get_statistics(cls, escola_id: str) -> Dict:
        """Get escola statistics"""
        try:
            # Get basic counts using RPC or direct queries
            stats = {}
            
            # Count usuarios
            usuarios_response = cls.get_supabase().table("usuarios").select("id", count="exact").eq("escola_id", escola_id).execute()
            stats['total_usuarios'] = usuarios_response.count
            
            # Count monitores
            monitores_response = cls.get_supabase().table("usuarios").select("id", count="exact").eq("escola_id", escola_id).eq("tipo_usuario", "MONITOR").execute()
            stats['total_monitores'] = monitores_response.count
            
            # Count secretarios
            secretarios_response = cls.get_supabase().table("usuarios").select("id", count="exact").eq("escola_id", escola_id).eq("tipo_usuario", "SECRETARIO").execute()
            stats['total_secretarios'] = secretarios_response.count
            
            # Count rotas
            rotas_response = cls.get_supabase().table("rotas").select("id", count="exact").eq("escola_id", escola_id).execute()
            stats['total_rotas'] = rotas_response.count
            
            # Count alunos (through rotas)
            alunos_query = """
                SELECT COUNT(a.id) as total_alunos
                FROM alunos a
                JOIN rotas r ON a.rota_id = r.id
                WHERE r.escola_id = %s AND a.status = 'ATIVO'
            """
            # Note: This would need to be implemented as an RPC function in Supabase
            # For now, we'll use a simpler approach
            
            return stats
            
        except Exception as e:
            raise Exception(f"Error getting escola statistics: {str(e)}")
    
    @classmethod
    def validate_escola_data(cls, data: Dict) -> Dict:
        """Validate escola data before create/update"""
        errors = {}
        
        # Required fields
        required_fields = ['nome_escola']
        for field in required_fields:
            if not data.get(field):
                errors[field] = f"{field} é obrigatório"
        
        # Validate nome_escola uniqueness (for create)
        if 'nome_escola' in data and not errors.get('nome_escola'):
            existing = cls.find_by_nome(data['nome_escola'])
            if existing and existing.get('id') != data.get('id'):
                errors['nome_escola'] = "Nome da escola já existe"
        
        # Validate status
        if 'status' in data and data['status'] not in ['ATIVO', 'INATIVO']:
            errors['status'] = "Status deve ser ATIVO ou INATIVO"
        
        return errors
    
    @classmethod
    def create_with_validation(cls, data: Dict) -> Dict:
        """Create escola with validation"""
        errors = cls.validate_escola_data(data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        # Set default values
        if 'status' not in data:
            data['status'] = 'ATIVO'
        
        return cls.create(data)
    
    @classmethod
    def update_with_validation(cls, escola_id: str, data: Dict) -> Dict:
        """Update escola with validation"""
        # Get current data for validation
        current_data = cls.find_by_id(escola_id)
        if not current_data:
            raise ValueError("Escola não encontrada")
        
        # Merge data for validation
        validation_data = {**current_data, **data, 'id': escola_id}
        errors = cls.validate_escola_data(validation_data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        return cls.update(escola_id, data)

