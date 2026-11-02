from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0010_remove_dove_patrol_choice'),
    ]

    operations = [
        migrations.AlterField(
            model_name='patrol',
            name='name',
            field=models.CharField(max_length=100, unique=True),
        ),
        migrations.AddField(
            model_name='patrol',
            name='logo',
            field=models.ImageField(blank=True, null=True, upload_to='patrols/logos/'),
        ),
        migrations.AddField(
            model_name='patrol',
            name='start_year',
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='patrol',
            name='end_year',
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='patrol',
            name='achievements',
            field=models.TextField(blank=True),
        ),
        migrations.AlterField(
            model_name='patrol',
            name='description',
            field=models.TextField(blank=True, verbose_name='Brief details'),
        ),
        migrations.AlterModelOptions(
            name='patrol',
            options={'ordering': ['start_year', 'name']},
        ),
        migrations.CreateModel(
            name='PatrolPhoto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='patrols/history/')),
                ('caption', models.CharField(blank=True, max_length=200)),
                ('uploaded_at', models.DateTimeField(auto_now_add=True)),
                ('patrol', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='photos', to='main.patrol')),
            ],
            options={
                'ordering': ['uploaded_at', 'id'],
            },
        ),
    ]
