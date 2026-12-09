from django.core.management.base import BaseCommand

from notify.models import (
    Channel, Doctor, EventType, NotificationPreference,
)


class Command(BaseCommand):
    help = "Seed 3 doctors with different notification preferences"

    def handle(self, *args, **options):
        if Doctor.objects.exists():
            self.stdout.write(self.style.WARNING("Already seeded. Skipping."))
            return

        # Dr. Maryam (Cardiologist – Sensitive to everything)
        dr_maryam = Doctor.objects.create(
            name="Dr. Maryam Ahmadi",
            email="maryam@clinic.com",
            phone="09121111111",
            telegram_chat_id="100001",
        )
        NotificationPreference.objects.bulk_create([
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.SMS),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.TELEGRAM),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.EMERGENCY, channel=Channel.IN_APP),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.LAB_RESULT, channel=Channel.EMAIL),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.LAB_RESULT, channel=Channel.IN_APP),
            NotificationPreference(doctor=dr_maryam, event_type=EventType.APPOINTMENT, channel=Channel.IN_APP),
        ])

        # Dr. Ali (Dermatology – Telegram and email only)
        dr_ali = Doctor.objects.create(
            name="Dr. Ali Rezaei",
            email="ali@clinic.com",
            phone="09122222222",
            telegram_chat_id="100002",
        )
        NotificationPreference.objects.bulk_create([
            NotificationPreference(doctor=dr_ali, event_type=EventType.EMERGENCY, channel=Channel.TELEGRAM),
            NotificationPreference(doctor=dr_ali, event_type=EventType.EMERGENCY, channel=Channel.SMS),
            NotificationPreference(doctor=dr_ali, event_type=EventType.LAB_RESULT, channel=Channel.EMAIL),
            # Appointments are managed exclusively by the receptionist, so we won't set up any channel for this.
        ])

        # Dr. Sara (General Practitioner – In-App Only)
        dr_sara = Doctor.objects.create(
            name="Dr. Sara Hosseini",
            email="sara@clinic.com",
            phone="09123333333",
            telegram_chat_id="",
        )
        NotificationPreference.objects.bulk_create([
            NotificationPreference(doctor=dr_sara, event_type=EventType.EMERGENCY, channel=Channel.IN_APP),
            NotificationPreference(doctor=dr_sara, event_type=EventType.LAB_RESULT, channel=Channel.IN_APP),
            NotificationPreference(doctor=dr_sara, event_type=EventType.APPOINTMENT, channel=Channel.IN_APP),
        ])

        self.stdout.write(self.style.SUCCESS(
            f"Created {Doctor.objects.count()} doctors, "
            f"{NotificationPreference.objects.count()} preferences"
        ))
