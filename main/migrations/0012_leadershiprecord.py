from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0011_patrol_history'),
    ]

    operations = [
        migrations.CreateModel(
            name='LeadershipRecord',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='leadership_history/')),
                ('name', models.CharField(max_length=200)),
                ('leadership_position', models.CharField(max_length=200)),
                ('leadership_year', models.CharField(help_text='Enter a year or range, for example 2015–2018.', max_length=50)),
                ('years_of_service', models.CharField(max_length=100)),
                ('achievements', models.TextField()),
                ('bio', models.TextField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'verbose_name': 'Leadership history record',
                'verbose_name_plural': 'Leadership history records',
                'ordering': ['id'],
            },
        ),
    ]
