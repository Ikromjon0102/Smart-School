from django.apps import AppConfig

class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # Server ishga tushganda Scheduler ni yoqamiz
        # Faqat runserver qilganda 2 marta ishlamasligi uchun tekshiruv:
        import os
        if os.environ.get('RUN_MAIN', None) != 'true':
            from . import updater
            updater.start()
            print("⏰ Avto-sinxronizatsiya xizmati ishga tushdi (Har 2 daqiqada)")