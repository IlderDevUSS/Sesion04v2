from django.contrib.auth.models import BaseUserManager
from . import constants as user_constants

class UserManager(BaseUserManager):
    
    # Esta es la función base para crear CUALQUIER usuario
    def create_user(self, username, full_name, email, perfil, password=None, **extra_fields):
        if not username:
            raise ValueError('Se requiere un username')
        if not email:
            raise ValueError('Se requiere un email')
        if not full_name:
            raise ValueError('Se requiere el nombre completo')
        if not perfil:
            # Importa aquí para evitar el error circular
            from .models import Perfil
            if not isinstance(perfil, Perfil):
                 raise ValueError('Se requiere un objeto Perfil')

        email = self.normalize_email(email)
        user = self.model(
                username = username,
                full_name = full_name,
                email = email,
                perfil = perfil, # Asigna el objeto Perfil
                **extra_fields # 'mobile' u otros campos irán aquí
        )
        
        user.set_password(password)
        
        # Configura valores por defecto
        user.is_staff = extra_fields.get('is_staff', False)
        user.is_superuser = extra_fields.get('is_superuser', False)
        user.is_active = extra_fields.get('is_active', True)

        user.save(using=self._db)
        return user
    
    # Esta función la usa el comando 'createsuperuser'
    # Solo recibe los REQUIRED_FIELDS (que ahora son full_name y email)
    def create_superuser(self, username, email, full_name, password=None, **extra_fields):
        
        # Configura los flags de superusuario
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')

        # Importa aquí para evitar el error circular
        from .models import Perfil 
        
        # Busca automáticamente el perfil de Administrador
        try:
            admin_perfil = Perfil.objects.get(pk=user_constants.ADMINISTRADOR)
        except Perfil.DoesNotExist:
            raise ValueError(f"El perfil de Administrador (ID={user_constants.ADMINISTRADOR}) no existe. (Asegúrate de haber corrido el script del shell)")
        
        # Llama a 'create_user' (la función de arriba) con los datos correctos
        return self.create_user(
            username=username,
            full_name=full_name,
            email=email,
            perfil=admin_perfil, # Pasa el objeto Perfil de admin
            password=password,
            **extra_fields
        )

    def update_user(self, data_user):
        iduser = data_user.get('username');
        usuario = self.filter(pk=iduser).update(
            full_name = data_user.get('full_name'),
            email = self.normalize_email(data_user.get('email')),
            perfil_id = data_user.get('perfil_id'), 
            mobile = data_user.get('mobile')
        )

        return usuario