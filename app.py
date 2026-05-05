import click

from app import create_app
from app.extensions import db
from app.models import User

app = create_app()


@app.cli.command('create-admin')
@click.option('--name', prompt=True)
@click.option('--email', prompt=True)
@click.option('--password', prompt=True, hide_input=True, confirmation_prompt=True)
def create_admin(name, email, password):
    if User.query.filter_by(email=email).first():
        click.echo('User already exists.')
        return

    admin = User(full_name=name, email=email, role='admin')
    admin.set_password(password)
    db.session.add(admin)
    db.session.commit()
    click.echo('Admin created successfully.')


if __name__ == '__main__':
    app.run(debug=True)
