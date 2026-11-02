from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0004_alter_patrol_name'),
    ]

    operations = [
        migrations.AddField(
            model_name='galleryimage',
            name='category',
            field=models.CharField(
                choices=[
                    ('adventures', 'Adventures'),
                    ('service', 'Service'),
                    ('training', 'Training'),
                    ('camps-events', 'Camps & Events'),
                    ('other', 'Other'),
                ],
                default='other',
                max_length=20,
            ),
        ),
    ]
