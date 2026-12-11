from django.core.management.base import BaseCommand

from inventory.models import Inventory


class Command(BaseCommand):
    help = 'Adds or updates a small set of sample inventory items.'

    def handle(self, *args, **options):
        sample_items = [
            {
                'name': 'A4 Notebook',
                'description': 'Ruled A4 notebook',
                'quantity': 40,
                'price': '250.00',
            },
            {
                'name': 'Ballpoint Pen',
                'description': 'Blue ballpoint pen',
                'quantity': 100,
                'price': '30.00',
            },
            {
                'name': 'Stapler',
                'description': 'Desktop stapler',
                'quantity': 20,
                'price': '450.00',
            },
            {
                'name': 'USB Flash Drive',
                'description': '32 GB USB flash drive',
                'quantity': 25,
                'price': '900.00',
            },
            {
                'name': 'Printer Paper',
                'description': 'Ream of 500 A4 sheets',
                'quantity': 35,
                'price': '650.00',
            },
            {
                'name': 'Sticky Notes',
                'description': 'Pack of 100 sticky notes',
                'quantity': 50,
                'price': '180.00',
            },
            {'name': 'Pencil', 'description': 'HB graphite pencil', 'quantity': 120, 'price': '20.00'},
            {'name': 'A4 Binder', 'description': 'Heavy-duty A4 ring binder', 'quantity': 30, 'price': '380.00'},
            {'name': 'Marker Pen', 'description': 'Permanent marker pen', 'quantity': 80, 'price': '80.00'},
            {'name': 'Correction Fluid', 'description': 'Quick-dry correction fluid', 'quantity': 45, 'price': '150.00'},
            {'name': 'Desk Calendar', 'description': 'Annual desk calendar', 'quantity': 18, 'price': '550.00'},
            {'name': 'Whiteboard', 'description': 'Small magnetic whiteboard', 'quantity': 15, 'price': '1200.00'},
            {'name': 'Whiteboard Marker', 'description': 'Low-odor whiteboard marker', 'quantity': 90, 'price': '70.00'},
            {'name': 'Eraser', 'description': 'Large white eraser', 'quantity': 110, 'price': '25.00'},
            {'name': 'Sharpener', 'description': 'Metal pencil sharpener', 'quantity': 75, 'price': '35.00'},
            {'name': 'Ruler', 'description': '30 cm transparent ruler', 'quantity': 65, 'price': '60.00'},
            {'name': 'Envelope Pack', 'description': 'Pack of 50 C4 envelopes', 'quantity': 40, 'price': '320.00'},
            {'name': 'Manila Folder', 'description': 'Standard manila folder', 'quantity': 100, 'price': '20.00'},
            {'name': 'File Divider', 'description': 'Set of A4 file dividers', 'quantity': 55, 'price': '140.00'},
            {'name': 'Clipboard', 'description': 'Hardboard clipboard', 'quantity': 35, 'price': '220.00'},
            {'name': 'Paper Clips', 'description': 'Box of 100 paper clips', 'quantity': 70, 'price': '90.00'},
            {'name': 'Binder Clips', 'description': 'Assorted binder clips', 'quantity': 60, 'price': '120.00'},
            {'name': 'Rubber Bands', 'description': 'Bag of assorted rubber bands', 'quantity': 85, 'price': '75.00'},
            {'name': 'Staples Box', 'description': 'Box of standard staples', 'quantity': 95, 'price': '110.00'},
            {'name': 'Hole Punch', 'description': 'Two-hole paper punch', 'quantity': 22, 'price': '650.00'},
            {'name': 'Scissors', 'description': 'Medium office scissors', 'quantity': 32, 'price': '280.00'},
            {'name': 'Packing Tape', 'description': 'Clear packing tape roll', 'quantity': 48, 'price': '180.00'},
            {'name': 'Tape Dispenser', 'description': 'Desktop tape dispenser', 'quantity': 26, 'price': '420.00'},
            {'name': 'Label Roll', 'description': 'Roll of removable labels', 'quantity': 54, 'price': '260.00'},
            {'name': 'Desk Organizer', 'description': 'Plastic desk organizer', 'quantity': 24, 'price': '750.00'},
            {'name': 'Document Tray', 'description': 'Stackable document tray', 'quantity': 28, 'price': '680.00'},
            {'name': 'Waste Basket', 'description': 'Small office waste basket', 'quantity': 20, 'price': '500.00'},
            {'name': 'Notebook Cover', 'description': 'Transparent A4 notebook cover', 'quantity': 70, 'price': '40.00'},
            {'name': 'Index Cards', 'description': 'Pack of ruled index cards', 'quantity': 64, 'price': '200.00'},
            {'name': 'Notebook A5', 'description': 'Ruled A5 pocket notebook', 'quantity': 55, 'price': '180.00'},
            {'name': 'Graph Book', 'description': 'A4 squared graph book', 'quantity': 42, 'price': '300.00'},
            {'name': 'Drawing Book', 'description': 'A4 plain drawing book', 'quantity': 38, 'price': '320.00'},
            {'name': 'Calculator', 'description': 'Basic desktop calculator', 'quantity': 30, 'price': '850.00'},
            {'name': 'Desk Lamp', 'description': 'LED desk lamp', 'quantity': 16, 'price': '1450.00'},
            {'name': 'Extension Cable', 'description': '3-socket extension cable', 'quantity': 20, 'price': '980.00'},
            {'name': 'Cable Ties', 'description': 'Pack of reusable cable ties', 'quantity': 80, 'price': '160.00'},
            {'name': 'Mouse Pad', 'description': 'Standard cloth mouse pad', 'quantity': 42, 'price': '350.00'},
            {'name': 'Wireless Mouse', 'description': 'Compact wireless mouse', 'quantity': 18, 'price': '1100.00'},
            {'name': 'USB Cable', 'description': 'USB-A to USB-C cable', 'quantity': 36, 'price': '500.00'},
            {'name': 'Headphones', 'description': 'Wired over-ear headphones', 'quantity': 14, 'price': '1800.00'},
            {'name': 'Cleaning Cloth', 'description': 'Microfiber screen cloth', 'quantity': 90, 'price': '100.00'},
            {'name': 'Screen Cleaner', 'description': 'Bottle of screen cleaning solution', 'quantity': 34, 'price': '400.00'},
            {'name': 'Printer Ink Black', 'description': 'Black printer ink cartridge', 'quantity': 12, 'price': '2200.00'},
            {'name': 'Printer Ink Color', 'description': 'Color printer ink cartridge', 'quantity': 10, 'price': '2800.00'},
            {'name': 'Thermal Roll', 'description': 'Thermal receipt paper roll', 'quantity': 50, 'price': '140.00'},
            {'name': 'Receipt Book', 'description': 'Duplicating receipt book', 'quantity': 25, 'price': '300.00'},
            {'name': 'Invoice Book', 'description': 'Carbonless invoice book', 'quantity': 25, 'price': '350.00'},
            {'name': 'Cash Box', 'description': 'Lockable metal cash box', 'quantity': 8, 'price': '3200.00'},
            {'name': 'Name Badge', 'description': 'Reusable employee name badge', 'quantity': 45, 'price': '220.00'},
            {'name': 'Laminating Sheets', 'description': 'Pack of A4 laminating sheets', 'quantity': 30, 'price': '700.00'},
            {'name': 'Barcode Labels', 'description': 'Roll of self-adhesive barcode labels', 'quantity': 40, 'price': '480.00'},
        ]

        created_count = 0
        updated_count = 0

        for item_data in sample_items:
            _, created = Inventory.objects.update_or_create(
                name=item_data['name'],
                defaults={
                    'description': item_data['description'],
                    'quantity': item_data['quantity'],
                    'price': item_data['price'],
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Sample inventory ready: {created_count} created, '
                f'{updated_count} updated.'
            )
        )
