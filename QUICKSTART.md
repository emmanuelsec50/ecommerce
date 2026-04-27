# Quick Start Guide - E-Commerce App with M-Pesa

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
cd /home/emobilis/jj/project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Setup Database
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser  # Create admin account
```

### Step 3: Add Sample Products
```bash
python manage.py seed_products
```

### Step 4: Run Server
```bash
python manage.py runserver
```

Visit: `http://localhost:8000`

---

## 📱 M-Pesa Setup (Sandbox Testing)

### 1. Get M-Pesa Credentials
- Visit [M-Pesa Daraja Portal](https://developer.safaricom.co.ke)
- Create an account and new app
- Copy: Consumer Key, Consumer Secret, Passkey

### 2. Update settings.py
```python
MPESA_ENVIRONMENT = 'sandbox'
MPESA_BUSINESS_SHORTCODE = '174379'        # Sandbox shortcode
MPESA_CONSUMER_KEY = 'your_consumer_key'   # Your key from Daraja
MPESA_CONSUMER_SECRET = 'your_secret'      # Your secret from Daraja
MPESA_PASSKEY = 'bfb279f9aa9bdbcf158e97dd71a467cd'  # Sandbox passkey
MPESA_CALLBACK_URL = 'http://localhost:8000/api/payment-callback/'
```

### 3. Test Payment Flow
1. Go to http://localhost:8000
2. Register/Login
3. Add products to cart
4. Checkout
5. Enter test phone: **254708374149**
6. Complete payment with PIN: **123456**

---

## 🔑 User Credentials

**Admin/Django Shell:**
```bash
python manage.py createsuperuser
# Then visit http://localhost:8000/admin
```

**Test Customer:**
- Username: `testuser`
- Password: `testpass123`
- Or register a new account

---

## 📋 Key Features Implemented

✅ User Authentication (Register/Login/Logout)
✅ Product Listing & Details
✅ Shopping Cart (Add/Update/Remove)
✅ Checkout Process
✅ M-Pesa STK Push Integration
✅ Payment Status Tracking
✅ Order Confirmation
✅ Admin Panel for Management
✅ Error Handling & Validation
✅ Responsive Design

---

## 🔧 Project Files Structure

```
app/
├── models.py              → Product, Cart, Order, Payment models
├── views.py               → All business logic & M-Pesa integration
├── urls.py                → URL routing
├── utils.py               → M-Pesa helper functions
├── admin.py               → Admin interface setup
├── management/
│   └── commands/
│       └── seed_products.py  → Sample data seeding
└── templates/app/
    ├── base.html          → Base template with styling
    ├── login.html
    ├── register.html
    ├── product_list.html  → Product showcase
    ├── product_detail.html
    ├── cart.html
    ├── checkout.html
    ├── initiate_payment.html   → M-Pesa payment form
    ├── payment_pending.html    → Payment status polling
    └── order_confirmation.html → Order receipt
```

---

## 🧪 Testing Checklist

- [ ] Register new user
- [ ] Login with credentials
- [ ] Browse products
- [ ] Add items to cart
- [ ] Update cart quantities
- [ ] Remove items from cart
- [ ] Proceed to checkout
- [ ] Enter valid phone number (254708374149)
- [ ] Enter delivery address
- [ ] Initiate M-Pesa payment
- [ ] Confirm payment with test PIN (123456)
- [ ] Verify order confirmation page
- [ ] Check admin panel for order details

---

## 🐛 Troubleshooting

**Issue: "ModuleNotFoundError: No module named 'PIL'"**
```bash
pip install Pillow
```

**Issue: "phone number not found" in M-Pesa**
- Use format: 254708374149 (with 254 prefix)
- Or: 0708374149 (system will convert)

**Issue: Callback not received**
- Ensure MPESA_CALLBACK_URL is correct in settings
- In production, must be HTTPS and publicly accessible

**Issue: Database errors**
```bash
rm db.sqlite3
python manage.py migrate
python manage.py seed_products
```

---

## 📚 Additional Commands

```bash
# Create database backup
python manage.py dumpdata > backup.json

# Load backup
python manage.py loaddata backup.json

# Open Django shell
python manage.py shell

# Check for issues
python manage.py check

# Run tests (when added)
python manage.py test
```

---

## 🌐 Production Deployment

Before going live:

1. **Set DEBUG = False** in settings.py
2. **Update ALLOWED_HOSTS** with your domain
3. **Use PostgreSQL** (not SQLite)
4. **Enable HTTPS** with SSL certificate
5. **Update M-Pesa to production** credentials
6. **Set environment variables** for secrets
7. **Deploy with Gunicorn + Nginx**
8. **Configure backup strategy**

---

## 📞 Support

For help or issues:
1. Check Django logs: `python manage.py runserver`
2. Admin panel: `http://localhost:8000/admin`
3. M-Pesa Daraja documentation: https://developer.safaricom.co.ke/

---

## 📝 Notes

- All monetary values are in **Kenyan Shillings (KES)**
- Phone numbers must be in **Kenyan format**
- M-Pesa callbacks are **asynchronous** - order status updates automatically
- Shopping cart is **user-specific** and persists across sessions
- Admin panel allows **full order and payment management**

---

**Happy Selling! 🎉**
