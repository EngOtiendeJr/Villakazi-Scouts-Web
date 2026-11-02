from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils import timezone

from marketplace.models import Product
from .models import GalleryImage, NewsItem


class StaticPagesSitemap(Sitemap):
    """Public pages with stable paths; omit lastmod when no reliable date exists."""

    def items(self):
        return [
            "home",
            "about",
            "contact",
            "news",
            "upcoming_events",
            "past_events",
            "events",
            "gallery",
            "patrol_system",
            "patrols",
            "crew_leaders",
            "leadership_history",
            "marketplace",
            "marketplace_products",
            "marketplace_services",
        ]

    def location(self, item):
        return reverse(item)


class GalleryCategorySitemap(Sitemap):
    """Only list gallery category paths that currently contain public images."""

    def items(self):
        return (
            GalleryImage.objects.values_list("category", flat=True)
            .distinct()
            .order_by("category")
        )

    def location(self, category):
        return reverse("gallery_category", kwargs={"category": category})

    def lastmod(self, category):
        return (
            GalleryImage.objects.filter(category=category)
            .order_by("-uploaded_at")
            .values_list("uploaded_at", flat=True)
            .first()
        )


class ProductCategorySitemap(Sitemap):
    """Use clean category paths instead of duplicate query-string URLs."""

    def items(self):
        return (
            Product.objects.filter(is_available=True)
            .values_list("category", flat=True)
            .distinct()
            .order_by("category")
        )

    def location(self, category):
        return reverse("marketplace_category", kwargs={"category": category})

    def lastmod(self, category):
        return (
            Product.objects.filter(category=category, is_available=True)
            .order_by("-updated_at")
            .values_list("updated_at", flat=True)
            .first()
        )


class PublishedNewsSitemap(Sitemap):
    """Published article URLs with each article's actual update time."""

    def items(self):
        return NewsItem.objects.filter(
            is_published=True,
            published_at__lte=timezone.now(),
        ).order_by("pk")

    def location(self, item):
        return reverse("news_detail", args=[item.pk])

    def lastmod(self, item):
        return item.updated_at
