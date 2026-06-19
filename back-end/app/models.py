from sqlalchemy import Column, Integer, String, Numeric, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Client(Base):
    __tablename__ = "clients"

    id    = Column(Integer, primary_key=True, index=True)
    name  = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(50), nullable=True)

    orders = relationship("Order", back_populates="client")


class Product(Base):
    __tablename__ = "products"

    id          = Column(Integer, primary_key=True, index=True)
    sku         = Column(String(50), unique=True, nullable=False, index=True)
    name        = Column(String(255), nullable=False)
    description = Column(String(500), nullable=True)
    price       = Column(Numeric(10, 2), nullable=False)


class OrderItem(Base):
    """Line item inside an order — stores quantity and price at time of purchase."""

    __tablename__ = "order_items"

    id         = Column(Integer, primary_key=True, index=True)
    order_id   = Column(Integer, ForeignKey("orders.id",   ondelete="CASCADE"),  nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    quantity   = Column(Integer, nullable=False, default=1)
    unit_price = Column(Numeric(10, 2), nullable=False)  # ціна на момент замовлення

    order   = relationship("Order",   back_populates="items")
    product = relationship("Product")


class Order(Base):
    __tablename__ = "orders"

    id          = Column(Integer, primary_key=True, index=True)
    client_id   = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"), nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False, default=0)

    client = relationship("Client", back_populates="orders")
    items  = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")