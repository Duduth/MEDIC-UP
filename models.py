from extensions import db
from datetime import datetime
from flask_login import UserMixin
from sqlalchemy import func, extract, Numeric


# =========================
# USER
# =========================
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # admin / commercial
    zone = db.Column(db.String(100))
    project = db.Column(db.String(50), nullable=False)  # nasderm / nasmedic
    # active = db.Column(db.Boolean, default=True)

    # Flask-Login
    @property
    def is_active(self):
        return True

    def __repr__(self):
        return f'<User {self.username}>'

    def get_monthly_ca(self, year, month):
        if self.project == 'nasmedic':
            farmalfa_ca = db.session.query(
                func.sum(FarmalfaSale.quantity * FarmalfaSale.price)
            ).filter(
                FarmalfaSale.commercial_id == self.id,
                extract('year', FarmalfaSale.date) == year,
                extract('month', FarmalfaSale.date) == month
            ).scalar() or 0

            trois_ca = db.session.query(
                func.sum(OpalaSale.quantity * OpalaSale.price)
            ).filter(
                OpalaSale.commercial_id == self.id,
                extract('year', OpalaSale.date) == year,
                extract('month', OpalaSale.date) == month
            ).scalar() or 0

            return {
                'farmalfa_favre': float(farmalfa_ca),
                'trois_chene': float(trois_ca),
                'total': float(farmalfa_ca + trois_ca)
            }

        else:
            hra_ca = db.session.query(
                func.sum(HRASale.quantity * HRASale.price)
            ).filter(
                HRASale.commercial_id == self.id,
                extract('year', HRASale.date) == year,
                extract('month', HRASale.date) == month
            ).scalar() or 0

            ramo_ca = db.session.query(
                func.sum(RamopharmaSale.quantity * RamopharmaSale.price)
            ).filter(
                RamopharmaSale.commercial_id == self.id,
                extract('year', RamopharmaSale.date) == year,
                extract('month', RamopharmaSale.date) == month
            ).scalar() or 0

            return {
                'nova_pharma': float(hra_ca),
                'ramopharma': float(ramo_ca),
                'total': float(hra_ca + ramo_ca)
            }


# =========================
# PROSPECTION
# =========================
class Prospection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    commercial_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    nom_client = db.Column(db.String(100), nullable=False)
    specialite = db.Column(db.String(100))
    structure = db.Column(db.String(100))
    telephone = db.Column(db.String(15))
    profils_prospect = db.Column(db.String(200))
    produits_presentes = db.Column(db.String(200))
    produits_prescrits = db.Column(db.String(200))

    commercial = db.relationship('User', backref='prospections')


# =========================
# PLANNING
# =========================
class Planning(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    commercial_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)


# =========================
# PRODUCTS
# =========================
class HRAProduct(db.Model):
    __tablename__ = 'nova_pharma_product'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    default_price = db.Column(Numeric(10, 2), nullable=False)


class RamopharmaProduct(db.Model):
    __tablename__ = 'ramopharma_product'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    default_price = db.Column(Numeric(10, 2), nullable=False)


class FarmalfaProduct(db.Model):
    __tablename__ = 'eric_favre_product'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    default_price = db.Column(Numeric(10, 2), nullable=False)


class OpalaProduct(db.Model):
    __tablename__ = 'trois_chene_product'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    default_price = db.Column(Numeric(10, 2), nullable=False)


# =========================
# SALES
# =========================
class HRASale(db.Model):
    __tablename__ = 'nova_pharma_sale'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('nova_pharma_product.id'))
    quantity = db.Column(db.Integer)
    price = db.Column(Numeric(10, 2))
    date = db.Column(db.Date)
    commercial_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    project = db.Column(db.String(50), default='nasderm')  # AJOUTÉ

    product = db.relationship('HRAProduct')
    commercial = db.relationship('User')


class RamopharmaSale(db.Model):
    __tablename__ = 'ramopharma_sale'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('ramopharma_product.id'))
    quantity = db.Column(db.Integer)
    price = db.Column(Numeric(10, 2))
    date = db.Column(db.Date)
    commercial_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    project = db.Column(db.String(50), default='nasderm')  # AJOUTÉ

    product = db.relationship('RamopharmaProduct')
    commercial = db.relationship('User')


class FarmalfaSale(db.Model):
    __tablename__ = 'eric_favre_sale'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('eric_favre_product.id'))
    quantity = db.Column(db.Integer)
    price = db.Column(Numeric(10, 2))
    date = db.Column(db.Date)
    commercial_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    project = db.Column(db.String(50), default='nasmedic')  # AJOUTÉ

    product = db.relationship('FarmalfaProduct')
    commercial = db.relationship('User')


class OpalaSale(db.Model):
    __tablename__ = 'trois_chene_sale'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('trois_chene_product.id'))
    quantity = db.Column(db.Integer)
    price = db.Column(Numeric(10, 2))
    date = db.Column(db.Date)
    commercial_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    project = db.Column(db.String(50), default='nasmedic')  # AJOUTÉ

    product = db.relationship('OpalaProduct')
    commercial = db.relationship('User')