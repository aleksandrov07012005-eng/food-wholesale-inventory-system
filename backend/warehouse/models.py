# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Admin(models.Model):
    email = models.CharField(unique=True, max_length=255)
    full_name = models.CharField(max_length=255)
    password_hash = models.CharField(max_length=255)
    role = models.CharField(max_length=32)
    is_active = models.BooleanField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'Admin'


class Batch(models.Model):
    product = models.ForeignKey('Product', models.DO_NOTHING)
    supplier = models.ForeignKey('Supplier', models.DO_NOTHING)
    location = models.ForeignKey('Storagelocation', models.DO_NOTHING)
    batch_number = models.CharField(unique=True, max_length=100)
    quantity = models.IntegerField()
    production_date = models.DateField()
    expiry_date = models.DateField()
    status = models.CharField(max_length=32)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'Batch'


class Forecast(models.Model):
    product = models.ForeignKey('Product', models.DB_CASCADE)
    target_date = models.DateField()
    predicted_demand = models.IntegerField()
    model_version = models.CharField(max_length=50)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'Forecast'


class Inventorytransaction(models.Model):
    batch = models.ForeignKey(Batch, models.DO_NOTHING)
    user = models.ForeignKey(Admin, models.DO_NOTHING)
    type = models.CharField(max_length=32)
    quantity = models.IntegerField()
    transaction_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'InventoryTransaction'


class Order(models.Model):
    type = models.CharField(max_length=32)
    status = models.CharField(max_length=32)
    created_by = models.ForeignKey(Admin, models.DO_NOTHING, db_column='created_by')
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'Order'


class Orderitem(models.Model):
    order = models.ForeignKey(Order, models.DB_CASCADE)
    product = models.ForeignKey('Product', models.DO_NOTHING)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'OrderItem'
        unique_together = (('order', 'product'),)


class Product(models.Model):
    sku = models.CharField(unique=True, max_length=50)
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=100)
    shelf_life_days = models.IntegerField()
    min_stock = models.IntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'Product'


class Purchaserecommendation(models.Model):
    product = models.ForeignKey(Product, models.DB_CASCADE)
    recommended_qty = models.IntegerField()
    order_date = models.DateField()
    is_approved = models.BooleanField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'PurchaseRecommendation'


class Saleshistory(models.Model):
    product = models.ForeignKey(Product, models.DO_NOTHING)
    sale_date = models.DateField()
    quantity = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'SalesHistory'


class Storagelocation(models.Model):
    zone = models.CharField(max_length=50)
    rack = models.CharField(max_length=50)
    cell = models.CharField(max_length=50)
    capacity = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'StorageLocation'
        unique_together = (('zone', 'rack', 'cell'),)


class Supplier(models.Model):
    name = models.CharField(max_length=255)
    contact_info = models.TextField()
    lead_time_days = models.IntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'Supplier'
