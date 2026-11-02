from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0005_galleryimage_category'),
    ]

    operations = [
        migrations.AlterField(
            model_name='galleryimage',
            name='category',
            field=models.CharField(
                choices=[
                    ('adventures', 'Adventures'),
                    ('service', 'Service'),
                    ('training', 'Training'),
                    ('camps', 'Camps'),
                    ('events', 'Events'),
                    ('camps-events', 'Camps & Events'),
                    ('other', 'Other'),
                ],
                default='other',
                max_length=20,
            ),
        ),
    ]
