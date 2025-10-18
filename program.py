from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, Float, Date, ForeignKey
import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db = SQLAlchemy(app)


class Usuario(db.Model):
    id_usuario: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str]
    email: Mapped[str]
    password: Mapped[str]
    rol: Mapped[str]


class Cliente(db.Model):
    id_cliente: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str]
    direccion: Mapped[str]
    telefono: Mapped[str]
    email: Mapped[str]
    facturas = db.relationship("Factura", backref="cliente", lazy=True)


class Producto(db.Model):
    id_producto: Mapped[int] = mapped_column(primary_key=True)
    descripcion: Mapped[str]
    precio: Mapped[float]
    stock: Mapped[int]


class Factura(db.Model):
    id_factura: Mapped[int] = mapped_column(primary_key=True)
    id_cliente: Mapped[int] = mapped_column(ForeignKey("cliente.id_cliente"))
    fecha: Mapped[datetime.date]
    total: Mapped[float]


class DetalleFactura(db.Model):
    id_detalle: Mapped[int] = mapped_column(primary_key=True)
    id_factura: Mapped[int] = mapped_column(ForeignKey("factura.id_factura"))
    id_producto: Mapped[int] = mapped_column(ForeignKey("producto.id_producto"))
    cantidad: Mapped[int]
    precio_unitario: Mapped[float]
    subtotal: Mapped[float]

with app.app_context():
    db.create_all()

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = Usuario.query.filter_by(email=email, password=password).first()

        if user and user.rol == "admin":
            return redirect(url_for("adminDashboard"))
        elif user and user.rol == "user":
            return redirect(url_for("main"))
        else:
            return "Credenciales incorrectas o no tienes permisos", 401
    return render_template("index.html")

@app.route("/crear_usuario", methods=["POST"])
def crear_usuario():
    nombre = request.form["nombre"]
    email = request.form["email"]
    password = request.form["password"]
    rol = request.form["rol"]

    nuevo_usuario = Usuario(
        nombre=nombre,
        email=email,
        password=password,
        rol=rol
    )

    db.session.add(nuevo_usuario)
    db.session.commit()

    return redirect(url_for("admin"))

@app.route("/crear_producto", methods=["POST"])
def crear_producto():
    nombre = request.form["nombre"]
    precio = request.form["precio"]
    stock = request.form["stock"]

    nuevo_producto = Producto(
        descripcion=nombre,
        precio=precio,
        stock=stock
    )

    db.session.add(nuevo_producto)
    db.session.commit()

    return redirect(url_for("admin_productos"))

@app.route("/editar_producto/<int:id>", methods=["GET", "POST"])
def editar_producto(id):
    producto = Producto.query.get_or_404(id)
    if request.method == "POST":
        producto.descripcion = request.form["nombre"]
        producto.precio = request.form["precio"]
        producto.stock = request.form["stock"]

        db.session.commit()
        return redirect(url_for("admin_productos"))

    return render_template("editarProducto.html", producto=producto)

@app.route("/eliminar_producto/<int:id>", methods=["POST"])
def eliminar_producto(id):
     producto = Producto.query.get_or_404(id)
     db.session.delete(producto)
     db.session.commit()
     return redirect(url_for("admin_productos"))

@app.route("/crear_cliente", methods=["POST"])
def crear_cliente():
    nombre = request.form["nombre"]
    direccion = request.form["direccion"]
    telefono = request.form["telefono"]
    email = request.form["email"]

    nuevo_cliente = Cliente(
        nombre=nombre,
        direccion=direccion,
        telefono=telefono,
        email=email
    )

    db.session.add(nuevo_cliente)
    db.session.commit()

    return redirect(url_for("admin_clientes"))

@app.route("/editar_cliente/<int:id>", methods=["GET", "POST"])
def editar_cliente(id):
    cliente = Cliente.query.get_or_404(id)
    if request.method == "POST":
        cliente.nombre = request.form["nombre"]
        cliente.direccion = request.form["direccion"]
        cliente.telefono = request.form["telefono"]
        cliente.email = request.form["email"]

        db.session.commit()
        return redirect(url_for("admin_clientes"))

    return render_template("editarCliente.html", cliente=cliente)

@app.route("/eliminar_cliente/<int:id>", methods=["POST"])
def eliminar_cliente(id):
     cliente = Cliente.query.get_or_404(id)
     db.session.delete(cliente)
     db.session.commit()
     return redirect(url_for("admin_clientes"))

@app.route("/crear_factura", methods=["GET", "POST"])
def crear_factura():
    clientes = Cliente.query.all()
    productos = Producto.query.all()

    if request.method == "POST":
        id_cliente = request.form["cliente"]
        id_producto = request.form["producto"]
        cantidad = int(request.form["cantidad"])

        producto = Producto.query.get_or_404(id_producto)

        subtotal = producto.precio * cantidad
        total = subtotal

        nueva_factura = Factura(
            id_cliente=id_cliente,
            fecha=datetime.date.today(),
            total=total
        )
        db.session.add(nueva_factura)
        db.session.commit()

        detalle = DetalleFactura(
            id_factura=nueva_factura.id_factura,
            id_producto=id_producto,
            cantidad=cantidad,
            precio_unitario=producto.precio,
            subtotal=subtotal
        )
        db.session.add(detalle)

        producto.stock -= cantidad

        db.session.commit()

        return redirect(url_for("factura_detalle", id_factura=nueva_factura.id_factura))

    return render_template("crearFactura.html", clientes=clientes, productos=productos)

@app.route("/factura/<int:id_factura>")
def factura_detalle(id_factura):
    factura = Factura.query.get_or_404(id_factura)
    detalles = DetalleFactura.query.filter_by(id_factura=id_factura).all()
    return render_template("facturaDetalle.html", factura=factura, detalles=detalles)

@app.route("/adminDashboard")
def adminDashboard():
    return render_template("adminDashboard.html")

@app.route("/admin_clientes")
def admin_clientes():
    clientes = Cliente.query.all()
    return render_template("adminClientes.html", clientes=clientes)

@app.route("/admin_productos")
def admin_productos():
    productos = Producto.query.all()
    return render_template("adminProductos.html", productos=productos)

@app.route("/admin")
def admin():
    usuarios = Usuario.query.all()
    return render_template("admin.html", usuarios=usuarios)

@app.route("/main", methods=["GET", "POST"])
def main():
    clientes = Cliente.query.all()
    productos = Producto.query.all()
    cliente_id = request.args.get("cliente_id")

    if cliente_id:
        facturas = Factura.query.filter_by(id_cliente=cliente_id).all()
    else:
        facturas = Factura.query.all()

    return render_template(
        "main.html",
        clientes=clientes,
        productos=productos,
        facturas=facturas,
        cliente_id=cliente_id
    )

@app.route("/facturas")
def facturas():
    facturas = Factura.query.all()
    return render_template("facturas.html", facturas=facturas)

if __name__ == "__main__":
    app.run(debug=True)