"""
Frequencia model for SIG-TE
"""
from typing import Dict, List, Optional
from datetime import date, datetime
from src.models.base import BaseModel, TimestampMixin

class Frequencia(BaseModel, TimestampMixin):
    """Frequencia model class"""
    
    table_name = "frequencia"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Set timestamp properties
        if 'created_at' in kwargs:
            self.created_at = kwargs['created_at']
        if 'updated_at' in kwargs:
            self.updated_at = kwargs['updated_at']
    
    @classmethod
    def find_by_aluno(cls, aluno_id: str, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """Find frequencia records by aluno"""
        try:
            query = cls.get_supabase().table(cls.table_name).select("""
                *,
                alunos (
                    id,
                    nome_completo,
                    ra_aluno
                ),
                rotas (
                    id,
                    codigo_rota,
                    nome_rota
                ),
                usuarios (
                    id,
                    nome_completo
                )
            """).eq("aluno_id", aluno_id)
            
            if start_date:
                query = query.gte("data_frequencia", start_date)
            if end_date:
                query = query.lte("data_frequencia", end_date)
            
            response = query.order("data_frequencia", ascending=False).execute()
            return response.data or []
            
        except Exception as e:
            raise Exception(f"Error finding frequencia by aluno: {str(e)}")
    
    @classmethod
    def find_by_rota(cls, rota_id: str, data_frequencia: Optional[str] = None) -> List[Dict]:
        """Find frequencia records by rota"""
        try:
            query = cls.get_supabase().table(cls.table_name).select("""
                *,
                alunos (
                    id,
                    nome_completo,
                    ra_aluno
                ),
                rotas (
                    id,
                    codigo_rota,
                    nome_rota
                ),
                usuarios (
                    id,
                    nome_completo
                )
            """).eq("rota_id", rota_id)
            
            if data_frequencia:
                query = query.eq("data_frequencia", data_frequencia)
            
            response = query.order("data_frequencia", ascending=False).execute()
            return response.data or []
            
        except Exception as e:
            raise Exception(f"Error finding frequencia by rota: {str(e)}")
    
    @classmethod
    def find_by_monitor(cls, monitor_id: str, data_frequencia: Optional[str] = None) -> List[Dict]:
        """Find frequencia records by monitor"""
        try:
            query = cls.get_supabase().table(cls.table_name).select("""
                *,
                alunos (
                    id,
                    nome_completo,
                    ra_aluno
                ),
                rotas (
                    id,
                    codigo_rota,
                    nome_rota
                ),
                usuarios (
                    id,
                    nome_completo
                )
            """).eq("monitor_id", monitor_id)
            
            if data_frequencia:
                query = query.eq("data_frequencia", data_frequencia)
            
            response = query.order("data_frequencia", ascending=False).execute()
            return response.data or []
            
        except Exception as e:
            raise Exception(f"Error finding frequencia by monitor: {str(e)}")
    
    @classmethod
    def find_by_date_range(cls, start_date: str, end_date: str, filters: Optional[Dict] = None) -> List[Dict]:
        """Find frequencia records by date range"""
        try:
            query = cls.get_supabase().table(cls.table_name).select("""
                *,
                alunos (
                    id,
                    nome_completo,
                    ra_aluno
                ),
                rotas (
                    id,
                    codigo_rota,
                    nome_rota,
                    escolas (
                        nome_escola
                    )
                ),
                usuarios (
                    id,
                    nome_completo
                )
            """).gte("data_frequencia", start_date).lte("data_frequencia", end_date)
            
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            response = query.order("data_frequencia", ascending=False).execute()
            return response.data or []
            
        except Exception as e:
            raise Exception(f"Error finding frequencia by date range: {str(e)}")
    
    @classmethod
    def check_existing_record(cls, aluno_id: str, data_frequencia: str, tipo_viagem: str) -> Optional[Dict]:
        """Check if frequencia record already exists"""
        try:
            response = cls.get_supabase().table(cls.table_name).select("*").eq("aluno_id", aluno_id).eq("data_frequencia", data_frequencia).eq("tipo_viagem", tipo_viagem).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error checking existing record: {str(e)}")
    
    @classmethod
    def validate_frequencia_data(cls, data: Dict) -> Dict:
        """Validate frequencia data before create/update"""
        errors = {}
        
        # Required fields
        required_fields = ['aluno_id', 'rota_id', 'monitor_id', 'data_frequencia', 'tipo_viagem', 'status_frequencia']
        for field in required_fields:
            if not data.get(field):
                errors[field] = f"{field} é obrigatório"
        
        # Validate tipo_viagem
        if 'tipo_viagem' in data and data['tipo_viagem'] not in ['IDA', 'VOLTA']:
            errors['tipo_viagem'] = "Tipo de viagem deve ser IDA ou VOLTA"
        
        # Validate status_frequencia
        if 'status_frequencia' in data and data['status_frequencia'] not in ['PRESENTE', 'AUSENTE']:
            errors['status_frequencia'] = "Status de frequência deve ser PRESENTE ou AUSENTE"
        
        # Validate data_frequencia format
        if 'data_frequencia' in data and data['data_frequencia']:
            try:
                datetime.strptime(data['data_frequencia'], '%Y-%m-%d')
            except ValueError:
                errors['data_frequencia'] = "Formato de data inválido (YYYY-MM-DD)"
        
        # Validate foreign keys
        if 'aluno_id' in data and data['aluno_id']:
            from src.models.aluno import Aluno
            aluno = Aluno.find_by_id(data['aluno_id'])
            if not aluno:
                errors['aluno_id'] = "Aluno não encontrado"
            elif aluno.get('status') != 'ATIVO':
                errors['aluno_id'] = "Aluno não está ativo"
        
        if 'rota_id' in data and data['rota_id']:
            from src.models.rota import Rota
            rota = Rota.find_by_id(data['rota_id'])
            if not rota:
                errors['rota_id'] = "Rota não encontrada"
        
        if 'monitor_id' in data and data['monitor_id']:
            from src.models.usuario import Usuario
            monitor = Usuario.find_by_id(data['monitor_id'])
            if not monitor or monitor.get('tipo_usuario') != 'MONITOR':
                errors['monitor_id'] = "Monitor não encontrado"
        
        # Check for duplicate records (same aluno, date, and trip type)
        if not errors and not data.get('id'):  # Only for new records
            existing = cls.check_existing_record(
                data['aluno_id'], 
                data['data_frequencia'], 
                data['tipo_viagem']
            )
            if existing:
                errors['duplicate'] = "Registro de frequência já existe para este aluno, data e tipo de viagem"
        
        return errors
    
    @classmethod
    def create_with_validation(cls, data: Dict) -> Dict:
        """Create frequencia with validation"""
        errors = cls.validate_frequencia_data(data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        # Set default values
        if 'data_frequencia' not in data:
            data['data_frequencia'] = date.today().isoformat()
        
        return cls.create(data)
    
    @classmethod
    def update_with_validation(cls, frequencia_id: str, data: Dict) -> Dict:
        """Update frequencia with validation"""
        # Get current data for validation
        current_data = cls.find_by_id(frequencia_id)
        if not current_data:
            raise ValueError("Registro de frequência não encontrado")
        
        # Merge data for validation
        validation_data = {**current_data, **data, 'id': frequencia_id}
        errors = cls.validate_frequencia_data(validation_data)
        if errors:
            raise ValueError(f"Validation errors: {errors}")
        
        return cls.update(frequencia_id, data)
    
    @classmethod
    def bulk_create_attendance(cls, attendance_list: List[Dict]) -> List[Dict]:
        """Create multiple attendance records"""
        try:
            validated_records = []
            
            for record in attendance_list:
                errors = cls.validate_frequencia_data(record)
                if errors:
                    raise ValueError(f"Validation errors in record {record}: {errors}")
                
                # Set default date if not provided
                if 'data_frequencia' not in record:
                    record['data_frequencia'] = date.today().isoformat()
                
                validated_records.append(record)
            
            return cls.bulk_create(validated_records)
            
        except Exception as e:
            raise Exception(f"Error bulk creating attendance: {str(e)}")
    
    @classmethod
    def get_attendance_summary_by_period(cls, start_date: str, end_date: str, filters: Optional[Dict] = None) -> Dict:
        """Get attendance summary for a period"""
        try:
            records = cls.find_by_date_range(start_date, end_date, filters)
            
            total_records = len(records)
            presentes = len([r for r in records if r['status_frequencia'] == 'PRESENTE'])
            ausentes = total_records - presentes
            
            # Group by date
            by_date = {}
            for record in records:
                date_key = record['data_frequencia']
                if date_key not in by_date:
                    by_date[date_key] = {'presentes': 0, 'ausentes': 0}
                
                if record['status_frequencia'] == 'PRESENTE':
                    by_date[date_key]['presentes'] += 1
                else:
                    by_date[date_key]['ausentes'] += 1
            
            # Group by student
            by_student = {}
            for record in records:
                student_id = record['aluno_id']
                if student_id not in by_student:
                    by_student[student_id] = {
                        'nome': record['alunos']['nome_completo'],
                        'ra': record['alunos']['ra_aluno'],
                        'presentes': 0,
                        'ausentes': 0
                    }
                
                if record['status_frequencia'] == 'PRESENTE':
                    by_student[student_id]['presentes'] += 1
                else:
                    by_student[student_id]['ausentes'] += 1
            
            return {
                'periodo': {'inicio': start_date, 'fim': end_date},
                'resumo_geral': {
                    'total_registros': total_records,
                    'presentes': presentes,
                    'ausentes': ausentes,
                    'percentual_presenca': round((presentes / total_records * 100) if total_records > 0 else 0, 2)
                },
                'por_data': by_date,
                'por_aluno': list(by_student.values())
            }
            
        except Exception as e:
            raise Exception(f"Error getting attendance summary: {str(e)}")
    
    @classmethod
    def get_daily_attendance_for_route(cls, rota_id: str, data_frequencia: str) -> Dict:
        """Get daily attendance for a specific route"""
        try:
            # Get all students in the route
            from src.models.aluno import Aluno
            students = Aluno.find_by_rota(rota_id, "ATIVO")
            
            # Get attendance records for the date
            attendance_records = cls.find_by_rota(rota_id, data_frequencia)
            
            # Create attendance map
            attendance_map = {}
            for record in attendance_records:
                key = f"{record['aluno_id']}_{record['tipo_viagem']}"
                attendance_map[key] = record
            
            # Build complete attendance list
            attendance_list = []
            for student in students:
                ida_key = f"{student['id']}_IDA"
                volta_key = f"{student['id']}_VOLTA"
                
                attendance_list.append({
                    'aluno': student,
                    'ida': attendance_map.get(ida_key),
                    'volta': attendance_map.get(volta_key)
                })
            
            # Calculate summary
            ida_presentes = len([a for a in attendance_list if a['ida'] and a['ida']['status_frequencia'] == 'PRESENTE'])
            volta_presentes = len([a for a in attendance_list if a['volta'] and a['volta']['status_frequencia'] == 'PRESENTE'])
            total_students = len(students)
            
            return {
                'data': data_frequencia,
                'rota_id': rota_id,
                'total_alunos': total_students,
                'resumo': {
                    'ida_presentes': ida_presentes,
                    'volta_presentes': volta_presentes,
                    'ida_percentual': round((ida_presentes / total_students * 100) if total_students > 0 else 0, 2),
                    'volta_percentual': round((volta_presentes / total_students * 100) if total_students > 0 else 0, 2)
                },
                'alunos': attendance_list
            }
            
        except Exception as e:
            raise Exception(f"Error getting daily attendance for route: {str(e)}")

