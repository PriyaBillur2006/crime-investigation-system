from flask import Flask, session, render_template
import os
from translations import TRANSLATIONS
# from flask_socketio import SocketIO
# from flask_caching import Cache

# socketio = SocketIO()
# cache = Cache(config={'CACHE_TYPE': 'SimpleCache', 'CACHE_DEFAULT_TIMEOUT': 300})

def create_app():
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.secret_key = 'supersecretkey_advanced_cis'

    # Configuration for file uploads
    UPLOAD_FOLDER = os.path.join(app.root_path, '..', 'static', 'uploads', 'evidence')
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    
    # Initialize extensions
    # socketio.init_app(app)
    # cache.init_app(app)

    # Context processors
    @app.context_processor
    def inject_translations():
        lang = session.get('lang', 'en')
        def translate(key):
            return TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
        return dict(_t=translate, current_lang=lang)

    # Register blueprints
    from .routes.auth import auth_bp
    from .routes.public import public_bp
    from .routes.admin import admin_bp
    from .routes.police import police_bp
    from .routes.authority import authority_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(police_bp, url_prefix='/police')
    app.register_blueprint(authority_bp, url_prefix='/authority')

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('500.html'), 500

    return app
