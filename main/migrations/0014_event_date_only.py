from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0013_update_leader_activity_help_text'),
    ]

    operations = [
        migrations.AlterField(
            model_name='event',
            name='date',
            field=models.DateField(
                help_text="Enter the event's start date.",
                verbose_name='Start date',
            ),
        ),
        migrations.AlterField(
            model_name='event',
            name='end_date',
            field=models.DateField(
                blank=True,
                help_text='Optional end date for multi-day events',
                null=True,
            ),
        ),
    ]