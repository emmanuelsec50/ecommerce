from django.core.management.base import BaseCommand
from app.models import Product


class Command(BaseCommand):
    help = 'Seed sample products into the database'

    def handle(self, *args, **options):
        products = [
            {
                'name': 'Laptop Computer',
                'description': 'High-performance laptop for work and gaming. Features 16GB RAM, 512GB SSD, Intel i7 processor.',
                'price': 89999.99,
                'stock': 5,
            },
            {
                'name': 'Wireless Mouse',
                'description': 'Ergonomic wireless mouse with long battery life. Compatible with all devices.',
                'price': 1500.00,
                'stock': 50,
            },
            {
                'name': 'USB-C Cable',
                'description': 'Durable 2-meter USB-C charging and data cable. Fast charging support.',
                'price': 800.00,
                'stock': 100,
            },
            {
                'name': 'Monitor 27 inch',
                'description': '4K curved monitor with 144Hz refresh rate. Perfect for gaming and design work.',
                'price': 35000.00,
                'stock': 10,
            },
            {
                'name': 'Keyboard Mechanical',
                'description': 'RGB mechanical keyboard with Cherry MX switches. Quiet operation, programmable keys.',
                'price': 8500.00,
                'stock': 25,
            },
            {
                'name': 'Headphones Wireless',
                'description': 'Premium noise-cancelling wireless headphones with 30-hour battery life.',
                'price': 15000.00,
                'stock': 15,
            },
            {
                'name': 'Smartphone Stand',
                'description': 'Adjustable phone stand for desk or table. Compatible with all phone sizes.',
                'price': 1200.00,
                'stock': 75,
            },
            {
                'name': 'Power Bank 20000mAh',
                'description': 'Fast charging power bank with 20000mAh capacity. USB-A and USB-C ports.',
                'price': 3500.00,
                'stock': 40,
            },
            {
                'name': 'Webcam 1080p',
                'description': 'Full HD webcam for video calls and streaming. Built-in microphone.',
                'price': 4500.00,
                'stock': 30,
            },
            {
                'name': 'External SSD 1TB',
                'description': 'Fast 1TB external SSD for backup and portable storage. USB 3.1 interface.',
                'price': 12000.00,
                'stock': 20,
            },
        ]

        created_count = 0
        for product_data in products:
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults={
                    'description': product_data['description'],
                    'price': product_data['price'],
                    'stock': product_data['stock'],
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created: {product.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'⚠ Already exists: {product.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅ Seeding complete! Created {created_count} new products.'
            )
        )
