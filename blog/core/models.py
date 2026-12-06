from django.db import models
from django.conf import settings

from modelcluster.contrib.taggit import ClusterTaggableManager
from modelcluster.fields import ParentalKey
from taggit.models import TaggedItemBase

from wagtail import blocks
from wagtail.images.blocks import ImageBlock
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.fields import RichTextField, StreamField
from wagtail.models import Page, Orderable
from wagtail.search import index
from wagtailmarkdown.blocks import MarkdownBlock


class HomePage(Page):
    intro = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel('intro')
    ]


class BlogPageTag(TaggedItemBase):
    content_object = ParentalKey(
        'BlogPage',
        related_name='tagged_items',
        on_delete=models.CASCADE
    )


class BlogTagIndexPage(Page):

    def get_context(self, request):

        # Filter by tag
        tag = request.GET.get('tag')
        blogpages = BlogPage.objects.filter(tags__name=tag)

        # Update template context
        context = super().get_context(request)
        context['blogpages'] = blogpages
        return context


class BlogPage(Page):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    date = models.DateField("Post date")
    intro = models.CharField(max_length=250)
    text = StreamField([
        ('heading', blocks.CharBlock(form_classname="title")),
        ('paragraph', blocks.RichTextBlock()),
        ('image', ImageBlock()),
        ('markdown', MarkdownBlock()),
    ], 
    null=True,
    blank=True,
    block_counts={
        'heading': {'min_num': 1},
        'image': {'max_num': 5},
    })
    tags = ClusterTaggableManager(through=BlogPageTag, blank=True)
    featured = models.BooleanField(default=False)

    def main_image(self):
        try: 
            gallery_item = self.gallery_images.first()
            if gallery_item:
                return gallery_item.image.file.url
            else:
                return None
        except IndexError:
            return None
        
    def second_image(self):
        try:
            gallery_item = self.gallery_images.all()[1]
            if gallery_item:
                return gallery_item.image.file.url
            else:
                return None
        except IndexError:
            return None

    search_fields = Page.search_fields + [
        index.SearchField('intro'),
        index.SearchField('text'),
    ]

    content_panels = Page.content_panels + [
        MultiFieldPanel([
            FieldPanel('date'),
            FieldPanel('tags'),
        ], heading="Blog information"),
        FieldPanel('author'),
        FieldPanel('intro'),
        FieldPanel('text'),
        InlinePanel('gallery_images', label="Gallery images"),
        FieldPanel('featured'),
    ]


class BlogPageGalleryImage(Orderable):
    page = ParentalKey(BlogPage, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.CASCADE, related_name='+'
    )
    caption = models.CharField(blank=True, max_length=250)

    panels = [
        FieldPanel('image'),
        FieldPanel('caption'),
    ]

