import os
import shutil
import tempfile
import unittest
from datetime import datetime

from app import create_app
from config import Config
from models import (
    db,
    Admin,
    User,
    CollectionTarget,
    CollectionTheme,
    CollectionObject,
    Attachment,
)


class SecurityTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix='file-collection-tests-')
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.upload_dir = os.path.join(self.temp_dir, 'uploads')
        os.makedirs(self.upload_dir, exist_ok=True)

        self._original_config = {
            'SQLALCHEMY_DATABASE_URI': Config.SQLALCHEMY_DATABASE_URI,
            'UPLOAD_FOLDER': Config.UPLOAD_FOLDER,
            'SECRET_KEY': Config.SECRET_KEY,
        }

        Config.SQLALCHEMY_DATABASE_URI = f'sqlite:///{self.db_path}'
        Config.UPLOAD_FOLDER = self.upload_dir
        Config.SECRET_KEY = 'test-secret-key'

        os.environ.pop('DEFAULT_ADMIN_USERNAME', None)
        os.environ.pop('DEFAULT_ADMIN_PASSWORD', None)

        self.app = create_app()
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()

        with self.app.app_context():
            admin = Admin(username='admin')
            admin.set_password('admin-password')
            db.session.add(admin)

            target_a = CollectionTarget(name='Target A')
            target_b = CollectionTarget(name='Target B')
            db.session.add_all([target_a, target_b])
            db.session.flush()

            user_a = User(username='user-a', target_id=target_a.id)
            user_a.set_password('password123')
            user_b = User(username='user-b', target_id=target_b.id)
            user_b.set_password('password123')
            db.session.add_all([user_a, user_b])
            db.session.flush()

            theme = CollectionTheme(title='Theme', deadline=datetime(2030, 1, 1, 0, 0, 0))
            db.session.add(theme)
            db.session.flush()

            obj = CollectionObject(name='Object A', theme_id=theme.id, target_id=target_a.id)
            db.session.add(obj)
            db.session.flush()

            folder = os.path.join(self.upload_dir, f'theme_{theme.id}', f'object_{obj.id}')
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, 'proof.txt'), 'w', encoding='utf-8') as handle:
                handle.write('secret')

            attachment = Attachment(
                filename='proof.txt',
                original_name='proof.txt',
                collection_object_id=obj.id,
            )
            db.session.add(attachment)
            db.session.commit()

            self.admin_id = admin.id
            self.user_a_id = user_a.id
            self.user_b_id = user_b.id
            self.attachment_id = attachment.id

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

        self.client = None
        Config.SQLALCHEMY_DATABASE_URI = self._original_config['SQLALCHEMY_DATABASE_URI']
        Config.UPLOAD_FOLDER = self._original_config['UPLOAD_FOLDER']
        Config.SECRET_KEY = self._original_config['SECRET_KEY']
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def login_user(self, username, password, next_url=None):
        path = '/login'
        if next_url:
            path = f'/login?next={next_url}'
        return self.client.post(
            path,
            data={'username': username, 'password': password},
            follow_redirects=False,
        )

    def test_user_session_stores_user_namespace(self):
        self.login_user('user-a', 'password123')
        with self.client.session_transaction() as session:
            self.assertEqual(session.get('_user_id'), f'user:{self.user_a_id}')

    def test_regular_user_cannot_open_admin_dashboard(self):
        self.login_user('user-a', 'password123')
        response = self.client.get('/admin', follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/')

    def test_attachment_download_requires_ownership(self):
        self.login_user('user-b', 'password123')
        response = self.client.get(
            f'/download/attachment/{self.attachment_id}',
            follow_redirects=False,
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/')

    def test_attachment_delete_requires_login(self):
        response = self.client.post(
            f'/upload/delete-attachment/{self.attachment_id}',
            follow_redirects=False,
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.headers['Location'])

    def test_open_redirect_is_blocked(self):
        response = self.login_user('user-a', 'password123', 'https://evil.example/phish')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/')


if __name__ == '__main__':
    unittest.main()
