from datetime import timedelta

from django.utils import timezone

from django.core.management.base import BaseCommand

from cinema.models import Movie, Show


class Command(BaseCommand):
    help = "Seed 5 movies with 3 shows each"

    def handle(self, *args, **options):
        if Movie.objects.count() > 0:
            self.stdout.write(self.style.WARNING("Already seeded. Skipping."))
            return

        movies_data = [
            ("Inception", "Sci-Fi", 148, "A thief who steals corporate secrets through dream-sharing."),
            ("Interstellar", "Sci-Fi", 169, "A team travels through a wormhole in search of a new home."),
            ("The Dark Knight", "Action", 152, "Batman faces the Joker in Gotham City."),
            ("Pulp Fiction", "Crime", 154, "The lives of two mob hitmen intertwine."),
            ("Forrest Gump", "Drama", 142, "The story of a man with a low IQ who achieves great things."),
        ]

        base_time = timezone.now() + timedelta(days=1)

        for i, (title, genre, duration, desc) in enumerate(movies_data, start=1):
            movie = Movie.objects.create(
                title=title, genre=genre, duration_minutes=duration, description=desc
            )
            for j in range(3):
                Show.objects.create(
                    movie=movie,
                    show_time=base_time + timedelta(hours=j * 3),
                    total_seats=100,
                    available_seats=100,
                )

        self.stdout.write(self.style.SUCCESS(f"Created {Movie.objects.count()} movies with {Show.objects.count()} shows"))
