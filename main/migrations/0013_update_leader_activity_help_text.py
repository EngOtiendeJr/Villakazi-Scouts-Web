from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0012_leadershiprecord'),
    ]

    operations = [
        migrations.AlterField(
            model_name='crewleader',
            name='is_active',
            field=models.BooleanField(
                default=True,
                help_text='Inactive leaders are kept on record but hidden from public current-leader sections.',
            ),
        ),
        migrations.AlterField(
            model_name='patrolmember',
            name='is_active',
            field=models.BooleanField(
                default=True,
                help_text='Inactive members are kept on record but hidden from the current patrol roster.',
            ),
        ),
    ]