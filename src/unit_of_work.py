from sqlalchemy.orm import Session


class UnitOfWork:
    def __init__(self, db: Session):
        self._db = db
        self._objects_to_refresh = []
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.commit()
            self.refresh_objects()
        else:
            self.rollback()
    
    def add_object_to_refresh(self, obj):
        self._objects_to_refresh.append(obj)
    
    def commit(self):
        """Confirma la transacción"""
        self._db.commit()
    
    def rollback(self):
        """Deshace la transacción"""
        self._db.rollback()
    
    def refresh_objects(self):
        for obj in self._objects_to_refresh:
            self._db.refresh(obj)
