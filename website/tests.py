from datetime import timedelta
import json
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import DemoRequest, TrustedPartner, TrustedPartnersSection, WebsitePopupAd


class DemoBookingTests(TestCase):
    def setUp(self):
        self.today = timezone.localdate()
        self.tomorrow = self.today + timedelta(days=1)

    def test_landing_and_subpages_include_demo_modal_and_trigger(self):
        for url_name in ("home", "features_page", "contact_page", "pricing_page", "pos_showcase_page"):
            response = self.client.get(reverse(url_name), HTTP_HOST="127.0.0.1")
            self.assertEqual(response.status_code, 200)
            html = response.content.decode("utf-8")
            self.assertIn('id="demoBookingModal"', html, msg=f"Missing modal on {url_name}")
            self.assertIn("data-open-demo-modal", html, msg=f"Missing trigger on {url_name}")
            self.assertIn(reverse("book_demo"), html, msg=f"Missing endpoint on {url_name}")

    def test_privacy_and_terms_state_no_vat_billing(self):
        for url_name in ("privacy_policy", "terms_of_service"):
            resp = self.client.get(reverse(url_name), HTTP_HOST="127.0.0.1")
            self.assertEqual(resp.status_code, 200)
            html = resp.content.decode("utf-8").lower()
            self.assertIn("not", html)
            self.assertIn("vat billing", html)

    def test_features_page_is_distinct_from_home_page(self):
        home_html = self.client.get(reverse("home"), HTTP_HOST="127.0.0.1").content.decode("utf-8")
        feat_resp = self.client.get(reverse("features_page"), HTTP_HOST="127.0.0.1")
        self.assertEqual(feat_resp.status_code, 200)
        feat_html = feat_resp.content.decode("utf-8")
        self.assertIn("Platform Capabilities", feat_html)
        self.assertIn("Upcoming &amp; Future Features", feat_html)
        self.assertIn("hero_pos_store.jpg", feat_html)
        self.assertIn("retail_checkout.jpg", feat_html)
        self.assertNotIn("Platform Capabilities", home_html)
        self.assertIn(f'href="{reverse("features_page")}"', feat_html)

    def test_book_demo_valid_form_creates_record(self):
        response = self.client.post(
            reverse("book_demo"),
            {
                "full_name": "Aarav Shrestha",
                "business_name": "Kathmandu Fresh Mart",
                "business_type": "grocery",
                "phone": "+977 9801234567",
                "email": "aarav@example.com",
                "preferred_date": self.tomorrow.isoformat(),
                "preferred_time_slot": "10:00-12:00",
                "demo_mode": "video",
                "message": "Need barcode scanner demo.",
            },
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertTrue(data["ok"])
        self.assertEqual(DemoRequest.objects.count(), 1)
        demo = DemoRequest.objects.first()
        self.assertEqual(demo.full_name, "Aarav Shrestha")
        self.assertEqual(demo.status, "pending")
        self.assertEqual(demo.preferred_date, self.tomorrow)

    def test_book_demo_json_payload_creates_record(self):
        response = self.client.post(
            reverse("book_demo"),
            data=json.dumps(
                {
                    "full_name": "Sita Gurung",
                    "business_name": "Himalayan Cafe",
                    "business_type": "restaurant_cafe",
                    "phone": "9812345678",
                    "preferred_date": self.today.isoformat(),
                    "preferred_time_slot": "14:00-16:00",
                    "demo_mode": "in_person",
                }
            ),
            content_type="application/json",
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(DemoRequest.objects.count(), 1)
        self.assertEqual(DemoRequest.objects.first().demo_mode, "in_person")

    def test_book_demo_rejects_past_date(self):
        yesterday = self.today - timedelta(days=1)
        response = self.client.post(
            reverse("book_demo"),
            {
                "full_name": "Test User",
                "business_name": "Test Store",
                "business_type": "grocery",
                "phone": "9800000000",
                "preferred_date": yesterday.isoformat(),
                "preferred_time_slot": "10:00-12:00",
                "demo_mode": "video",
            },
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data["ok"])
        self.assertIn("preferred_date", data["errors"])
        self.assertEqual(DemoRequest.objects.count(), 0)

    def test_book_demo_rejects_missing_fields_and_bad_phone(self):
        response = self.client.post(
            reverse("book_demo"),
            {
                "full_name": "",
                "business_name": "",
                "phone": "abc",
                "preferred_date": self.today.isoformat(),
                "preferred_time_slot": "10:00-12:00",
                "demo_mode": "video",
            },
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data["ok"])
        self.assertIn("full_name", data["errors"])
        self.assertIn("business_name", data["errors"])
        self.assertIn("phone", data["errors"])

    def test_admin_displays_demo_requests(self):
        DemoRequest.objects.create(
            full_name="Nabin Karki",
            business_name="Pokhara Mart",
            business_type="grocery",
            phone="9841234567",
            preferred_date=self.tomorrow,
            preferred_time_slot="12:00-14:00",
            demo_mode="phone",
        )
        User = get_user_model()
        admin_user = User.objects.create_superuser(
            username="super_demo_test",
            email="admin@example.com",
            password="StrongPassword123!",
        )
        self.client.force_login(admin_user)

        index_resp = self.client.get(reverse("admin:index"), HTTP_HOST="127.0.0.1")
        self.assertEqual(index_resp.status_code, 200)
        self.assertIn("Nabin Karki", index_resp.content.decode("utf-8"))

        list_resp = self.client.get(
            reverse("admin:website_demorequest_changelist"),
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(list_resp.status_code, 200)
        self.assertIn("Pokhara Mart", list_resp.content.decode("utf-8"))


class WebsitePopupAdTests(TestCase):
    GIF_1X1 = (
        b"GIF89a\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff"
        b"\x00\x00\x00!\xf9\x04\x01\x00\x00\x00\x00,\x00"
        b"\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
    )

    def test_active_popup_ad_renders_on_homepage_hero(self):
        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=media_dir):
                ad = WebsitePopupAd.objects.create(
                    title="Grow Your Store",
                    highlight_text="with Kelra POS",
                    badge_text="Limited Offer",
                    description="Fast billing, live stock control, and profit reports.",
                    image=SimpleUploadedFile("ad_banner.gif", self.GIF_1X1, content_type="image/gif"),
                    stat_1_title="14 Days",
                    stat_1_subtitle="Free Trial",
                    stat_2_title="0.2s",
                    stat_2_subtitle="Fast Billing",
                    features_text="POS Terminal\nInventory Stock\nThermal Receipts\nProfit Reports",
                    link_url="/register/",
                    button_text="Claim Offer",
                    secondary_button_text="More Details",
                    secondary_button_url="/features/",
                    is_active=True,
                )
                resp = self.client.get(reverse("home"), HTTP_HOST="127.0.0.1")
                self.assertEqual(resp.status_code, 200)
                html = resp.content.decode("utf-8")
                self.assertIn('id="heroPopupAdModal"', html)
                self.assertIn("Grow Your Store", html)
                self.assertIn("with Kelra POS", html)
                self.assertIn("Limited Offer", html)
                self.assertIn("14 Days", html)
                self.assertIn("Thermal Receipts", html)
                self.assertIn("Claim Offer", html)
                self.assertIn("More Details", html)
                self.assertIn(ad.image.url, html)

    def test_inactive_or_expired_popup_ad_is_not_rendered(self):
        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=media_dir):
                today = timezone.localdate()
                WebsitePopupAd.objects.create(
                    title="Inactive Ad",
                    image=SimpleUploadedFile("inactive.gif", self.GIF_1X1, content_type="image/gif"),
                    is_active=False,
                )
                WebsitePopupAd.objects.create(
                    title="Expired Ad",
                    image=SimpleUploadedFile("expired.gif", self.GIF_1X1, content_type="image/gif"),
                    is_active=True,
                    end_date=today - timedelta(days=1),
                )
                resp = self.client.get(reverse("home"), HTTP_HOST="127.0.0.1")
                self.assertEqual(resp.status_code, 200)
                html = resp.content.decode("utf-8")
                self.assertNotIn('id="heroPopupAdModal"', html)
                self.assertNotIn("Inactive Ad", html)
                self.assertNotIn("Expired Ad", html)

    def test_admin_popup_ad_changelist_and_add_view(self):
        User = get_user_model()
        admin_user = User.objects.create_superuser(
            username="super_ad_test",
            email="adadmin@example.com",
            password="StrongPassword123!",
        )
        self.client.force_login(admin_user)

        changelist = self.client.get(
            reverse("admin:website_websitepopupad_changelist"),
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(changelist.status_code, 200)
        add_view = self.client.get(
            reverse("admin:website_websitepopupad_add"),
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(add_view.status_code, 200)

        partner_list = self.client.get(
            reverse("admin:website_trustedpartner_changelist"),
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(partner_list.status_code, 200)
        partner_add = self.client.get(
            reverse("admin:website_trustedpartner_add"),
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(partner_add.status_code, 200)

    def test_trusted_partners_render_admin_logos_and_names(self):
        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=media_dir):
                p1 = TrustedPartner.objects.create(
                    name="LabSewa Mart",
                    subtitle="Diagnostic & Retail POS",
                    logo=SimpleUploadedFile("labsewa.gif", self.GIF_1X1, content_type="image/gif"),
                    is_active=True,
                )
                TrustedPartner.objects.create(
                    name="Hidden Store",
                    subtitle="Should not show",
                    logo=SimpleUploadedFile("hidden.gif", self.GIF_1X1, content_type="image/gif"),
                    is_active=False,
                )
                resp = self.client.get(reverse("home"), HTTP_HOST="127.0.0.1")
                self.assertEqual(resp.status_code, 200)
                html = resp.content.decode("utf-8")
                self.assertIn("Brands & Stores Powered by", html)
                self.assertIn("LabSewa Mart", html)
                self.assertIn(p1.logo.url, html)
                self.assertNotIn("Hidden Store", html)

    def test_trusted_partners_section_admin_controls_heading_stats_and_visibility(self):
        section = TrustedPartnersSection.objects.create(
            eyebrow="OUR STORE NETWORK",
            heading_prefix="Trusted Retailers on",
            heading_highlight="Kelra POS",
            stat_1_value="350+",
            stat_1_label="Active Counters",
            stat_2_value="99.95%",
            stat_2_label="Uptime",
            stat_3_value="24/7",
            stat_3_label="Local Support",
            is_active=True,
        )
        html = self.client.get(reverse("home"), HTTP_HOST="127.0.0.1").content.decode("utf-8")
        self.assertIn("OUR STORE NETWORK", html)
        self.assertIn("Trusted Retailers on", html)
        self.assertIn("Kelra POS", html)
        self.assertIn("350+", html)
        self.assertIn("Active Counters", html)

        section.is_active = False
        section.save()
        hidden_html = self.client.get(reverse("home"), HTTP_HOST="127.0.0.1").content.decode("utf-8")
        self.assertNotIn("OUR STORE NETWORK", hidden_html)

        User = get_user_model()
        admin_user = User.objects.create_superuser(
            username="super_sec_test",
            email="secadmin@example.com",
            password="StrongPassword123!",
        )
        self.client.force_login(admin_user)
        sec_list = self.client.get(
            reverse("admin:website_trustedpartnerssection_changelist"),
            HTTP_HOST="127.0.0.1",
        )
        self.assertEqual(sec_list.status_code, 200)

        admin_home = self.client.get(reverse("admin:index"), HTTP_HOST="127.0.0.1")
        self.assertEqual(admin_home.status_code, 200)
        admin_home_html = admin_home.content.decode("utf-8")
        self.assertIn("Add Popup Ad", admin_home_html)
        self.assertIn("Add Partner Logo", admin_home_html)
        self.assertIn("Website Popup Ads", admin_home_html)
        self.assertIn("Trusted Partners", admin_home_html)
