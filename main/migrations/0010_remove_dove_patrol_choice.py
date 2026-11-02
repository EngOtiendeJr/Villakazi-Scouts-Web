from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0009_crewleader_is_active_patrolmember_is_active'),
    ]

    operations = [
        migrations.AlterField(
            model_name='patrol',
            name='name',
            field=models.CharField(
                choices=[('LIO', 'LIO'), ('CAT', 'CAT')],
                max_length=10,
                unique=True,
            ),
        ),
    ]
