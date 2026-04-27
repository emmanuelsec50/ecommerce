# E-Commerce Django Web App with M-Pesa Integration

A complete e-commerce web application built with Django that allows users to browse products, add them to a shopping cart, and pay for purchases using M-Pesa (Kenyan mobile money service).

## Features

- **User Authentication**: User registration and login system
- **Product Catalog**: Browse and view product details
- **Shopping Cart**: Add/remove products, update quantities
- **Checkout**: Delivery address and contact information collection
- **M-Pesa Integration**: STK Push payment integration with M-Pesa Daraja API
- **Order Management**: Track orders and payments
- **Admin Panel**: Manage products, orders, and payments

## Project Structure

```
project/
├── manage.py                 # Django management script
├── requirements.txt          # Project dependencies
├── project/
│   ├── settings.py          # Django settings with M-Pesa config
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
└── app/
    ├── models.py             # Database models (Product, Cart, Order, Payment)
    ├── views.py              # View functions and logic
    ├── urls.py               # App URL patterns
    ├── admin.py              # Admin interface configuration
    ├── utils.py              # M-Pesa utility functions
    ├── migrations/           # Database migrations
    └── templates/app/        # HTML templates
        ├── base.html         # Base template
        ├── login.html
        ├── register.html
        ├── product_list.html
        ├── product_detail.html
        ├── cart.html
        ├── checkout.html
        ├── initiate_payment.html
        ├── payment_pending.html
        └── order_confirmation.html
```

## Installation & Setup

### 1. Create and Activate Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Create migrations for the app
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create a superuser for admin access
python manage.py createsuperuser
```

### 4. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 5. Configure M-Pesa Credentials

Edit `project/settings.py` and update the M-Pesa configuration:

```python
# M-Pesa Configuration
MPESA_ENVIRONMENT = 'sandbox'  # Use 'production' for live
MPESA_BUSINESS_SHORTCODE = 'your_shortcode'
MPESA_CONSUMER_KEY = 'your_consumer_key'
MPESA_CONSUMER_SECRET = 'your_consumer_secret'
MPESA_PASSKEY = 'your_passkey'
MPESA_CALLBACK_URL = 'https://yourdomain.com/api/payment-callback/'
```

**To get M-Pesa credentials:**
1. Go to [M-Pesa Daraja Portal](https://developer.safaricom.co.ke)
2. Log in or create an account
3. Create a new app
4. Copy the Consumer Key, Consumer Secret, and Passkey
5. For sandbox testing, use the provided test shortcode (174379)

### 6. Run the Development Server

```bash
python manage.py runserver
```

Visit `http://localhost:8000` to access the application.

## Usage

### As a Customer

1. **Register/Login**: Create an account or log in
2. **Browse Products**: View all available products
3. **Add to Cart**: Click on a product and add it to your cart
4. **Checkout**: Review cart and proceed to checkout
5. **Enter Details**: Provide phone number and delivery address
6. **Pay with M-Pesa**: Complete payment using M-Pesa STK Push
7. **Order Confirmation**: Receive order confirmation with tracking details

### As an Admin

1. Go to `http://localhost:8000/admin/`
2. Log in with superuser credentials
3. Manage:
   - Products (add, edit, delete)
   - Orders (view status, update)
   - Payments (track M-Pesa transactions)
   - Users and carts

## Database Models

### Product
- Name, Description, Price
- Stock quantity
- Product images
- Timestamps

### Cart & CartItem
- Shopping cart per user
- Multiple items with quantities
- Auto-calculated totals

### Order & OrderItem
- Order tracking with unique numbers
- Status: pending, processing, shipped, delivered, cancelled
- Delivery address and phone
- Associated items and pricing

### Payment
- M-Pesa transaction tracking
- Payment status: initiated, pending, completed, failed
- M-Pesa receipt numbers
- Callback handling

## M-Pesa Integration Details

### Payment Flow

1. **Initiate Payment**: User submits phone number and amount
2. **STK Push**: M-Pesa prompt appears on user's phone
3. **User Enters PIN**: Customer completes authentication
4. **Callback Received**: System receives payment confirmation
5. **Order Processing**: Order status updated to "processing"

### Sandbox Testing

For sandbox testing:
- **Test Phone**: 254708374149 (use format with 254 prefix)
- **Test PIN**: 123456
- **Test Amount**: Any amount works in sandbox

### Error Handling

The app includes comprehensive error handling for:
- Invalid phone numbers
- Network failures
- M-Pesa API errors
- Out of stock items
- Duplicate orders

## Security Considerations

1. **CSRF Protection**: All forms use Django's CSRF tokens
2. **Authentication**: All checkout and payment views require login
3. **Input Validation**: Phone numbers and amounts are validated
4. **HTTPS**: Use HTTPS in production
5. **Secrets**: Store sensitive M-Pesa credentials in environment variables

## Environment Variables (Production)

Create a `.env` file:

```
DEBUG=False
SECRET_KEY=your-secret-key
MPESA_CONSUMER_KEY=your_key
MPESA_CONSUMER_SECRET=your_secret
MPESA_BUSINESS_SHORTCODE=your_shortcode
MPESA_PASSKEY=your_passkey
MPESA_ENVIRONMENT=production
MPESA_CALLBACK_URL=https://yourdomain.com/api/payment-callback/
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

## Troubleshooting

### "Phone number not found" error
- Ensure phone number is in format: 254712345678 or 0712345678
- Check if phone is registered with M-Pesa

### Payment prompt not appearing
- Verify M-Pesa credentials in settings
- Check callback URL is accessible
- Ensure amount is valid

### Database errors
- Run migrations: `python manage.py migrate`
- Check database file permissions

### Template not found errors
- Ensure templates directory exists: `app/templates/app/`
- Restart Django server after creating templates

## Production Deployment

1. Set `DEBUG = False` in settings
2. Update `ALLOWED_HOSTS` with your domain
3. Use a production database (PostgreSQL recommended)
4. Set up HTTPS with SSL certificate
5. Use Gunicorn or uWSGI as WSGI server
6. Set up Nginx as reverse proxy
7. Configure M-Pesa to production environment
8. Update callback URL to live domain

Example Gunicorn command:
```bash
gunicorn project.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Product listing |
| `/product/<id>/` | GET | Product details |
| `/cart/` | GET | View shopping cart |
| `/cart/add/` | POST | Add item to cart |
| `/cart/remove/<id>/` | POST | Remove item from cart |
| `/checkout/` | POST | Initiate checkout |
| `/order/<id>/payment/initiate/` | POST | Start M-Pesa payment |
| `/order/<id>/confirmation/` | GET | Order confirmation |
| `/api/payment/status/<id>/` | GET | Check payment status |
| `/api/payment/callback/` | POST | M-Pesa callback endpoint |

## Support & Troubleshooting

For issues or questions:
1. Check Django debug output in terminal
2. Review `/admin/` for order and payment status
3. Test M-Pesa sandbox before going live
4. Verify phone numbers in correct format

## License

This project is provided as-is for educational and commercial use.

## Contributing

Feel free to fork and submit pull requests for improvements.

---

**Happy coding! 🚀**
