from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from business.models import BusinessProfile
from profiles.models import Store

from .models import Ticket, TicketReply
from .sanitizer import sanitize_rich_html

User = get_user_model()


class SupportWordEditorTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="storeowner",
            email="owner@example.com",
            password="Password123!",
            role="admin",
            trial_ends_at=timezone.localdate() + timedelta(days=10),
        )
        # Ensure Store & completed BusinessProfile so middleware allows dashboard pages
        store = self.user.profile.store
        if not store:
            store = Store.objects.create(name="Test Store")
            self.user.profile.store = store
            self.user.profile.save()

        BusinessProfile.objects.update_or_create(
            store=store,
            defaults={
                "restaurant_name": "Test Store",
                "address_line": "New Road",
                "city": "Kathmandu",
                "phone": "9801234567",
                "is_setup_complete": True,
            },
        )

        self.superuser = User.objects.create_superuser(
            username="superadmin_word",
            email="super@example.com",
            password="SuperPassword123!",
        )

    def test_sanitizer_strips_xss_and_keeps_word_formatting(self):
        dirty = (
            '<p style="color: #185abd; text-align: left"><b>Hello</b> <i>World</i></p>'
            '<ul><li>Item 1</li></ul>'
            '<script>alert("xss")</script>'
            '<a href="javascript:alert(1)" onclick="steal()">Bad</a>'
            '<a href="https://example.com">Good</a>'
        )
        cleaned = sanitize_rich_html(dirty)
        self.assertIn("<b>Hello</b>", cleaned)
        self.assertIn("<ul><li>Item 1</li></ul>", cleaned)
        self.assertIn('href="https://example.com"', cleaned)
        self.assertNotIn("<script", cleaned)
        self.assertNotIn("alert(", cleaned)
        self.assertNotIn("onclick", cleaned)
        self.assertNotIn("javascript:", cleaned)

    def test_dashboard_ticket_form_and_detail_use_msword_editor(self):
        self.client.force_login(self.user)

        create_get = self.client.get(reverse("support_ticket_create"), HTTP_HOST="127.0.0.1")
        self.assertEqual(create_get.status_code, 200)
        create_html = create_get.content.decode("utf-8")
        self.assertIn("data-msword-editor", create_html)
        self.assertIn("msword-editor.css", create_html)
        self.assertIn("msword-editor.js", create_html)

        post_resp = self.client.post(
            reverse("support_ticket_create"),
            {
                "subject": "Printer Setup Help",
                "category": "Hardware",
                "priority": "High",
                "description": "<p><strong>Need</strong> 80mm thermal setup.</p><script>bad()</script>",
            },
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(post_resp.status_code, 302)
        ticket = Ticket.objects.get(user=self.user)
        self.assertIn("<strong>Need</strong>", ticket.description)
        self.assertNotIn("<script", ticket.description)

        detail_resp = self.client.get(
            reverse("support_ticket_detail", args=[ticket.id]),
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(detail_resp.status_code, 200)
        detail_html = detail_resp.content.decode("utf-8")
        self.assertIn("msw-doc-sheet", detail_html)
        self.assertIn("<strong>Need</strong> 80mm thermal setup.", detail_html)
        self.assertIn("data-msword-editor", detail_html)

        reply_resp = self.client.post(
            reverse("support_ticket_detail", args=[ticket.id]),
            {"message": "<ul><li>Tried USB port 2</li></ul><script>x()</script>"},
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(reply_resp.status_code, 302)
        reply = TicketReply.objects.get(ticket=ticket)
        self.assertIn("<ul><li>Tried USB port 2</li></ul>", reply.message)
        self.assertNotIn("<script", reply.message)

    def test_admin_ticket_change_form_loads_msword_assets_and_doc_thread(self):
        ticket = Ticket.objects.create(
            user=self.user,
            store=self.user.profile.store,
            subject="Admin Word Check",
            category="Technical",
            priority="Medium",
            description="<p><u>Formatted</u> ticket body</p>",
        )
        TicketReply.objects.create(
            ticket=ticket,
            user=self.superuser,
            store=self.user.profile.store,
            message="<p><b>Support</b> reply body</p>",
        )

        self.client.force_login(self.superuser)
        admin_resp = self.client.get(
            reverse("admin:support_ticket_change", args=[ticket.id]),
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(admin_resp.status_code, 200)
        admin_html = admin_resp.content.decode("utf-8")
        self.assertIn("msword-editor.css", admin_html)
        self.assertIn("msword-editor.js", admin_html)
        self.assertIn("msw-doc-sheet", admin_html)
        self.assertIn("<u>Formatted</u> ticket body", admin_html)
        self.assertIn("<b>Support</b> reply body", admin_html)
