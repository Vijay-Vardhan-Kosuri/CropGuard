from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.audit.models import SystemSetting
from apps.disease_detection.models import DiseaseCategory, MLModelVersion
from apps.farms.models import (
    Crop,
    CropCycle,
    CropVariety,
    Farm,
    Field,
    FieldInspection,
    IrrigationRecord,
    SoilRecord,
)
from apps.knowledge.models import FAQItem, KnowledgeArticle
from apps.rbac.definitions import sync_rbac_definitions
from apps.rbac.models import Role, UserRoleAssignment
from apps.recommendations.models import DiseaseKnowledgeBase
from ml_pipeline.disease_model.inference import get_disease_model_metadata
from ml_pipeline.yield_model.inference import get_yield_model_metadata


class Command(BaseCommand):
    help = "Seed CropGuard with RBAC roles, demo users, crops, disease knowledge base, and sample farm records."

    def handle(self, *args, **options):
        self.stdout.write("Syncing RBAC roles and permissions...")
        sync_rbac_definitions()

        # 1. Demo users for all 8 roles
        demo_users = [
            (
                "superadmin@cropguard.local",
                "CropGuard!2026",
                "Dr. Aarav Mehta",
                "super_admin",
                "Pune,IN",
                True,
            ),
            (
                "admin@cropguard.local",
                "CropGuard!2026",
                "Priya Sharma",
                "admin",
                "Nagpur,IN",
                False,
            ),
            (
                "expert@cropguard.local",
                "CropGuard!2026",
                "Dr. Kavita Rao",
                "agricultural_expert",
                "Nashik,IN",
                False,
            ),
            (
                "farmer@cropguard.local",
                "CropGuard!2026",
                "Ramesh Patil",
                "farmer",
                "Pune,IN",
                False,
            ),
            (
                "officer@cropguard.local",
                "CropGuard!2026",
                "Suresh Deshmukh",
                "field_officer",
                "Satara,IN",
                False,
            ),
            (
                "researcher@cropguard.local",
                "CropGuard!2026",
                "Dr. Vikram Joshi",
                "research_analyst",
                "Bengaluru,IN",
                False,
            ),
            (
                "analyst@cropguard.local",
                "CropGuard!2026",
                "Neha Kulkarni",
                "data_analyst",
                "Hyderabad,IN",
                False,
            ),
            (
                "auditor@cropguard.local",
                "CropGuard!2026",
                "Anil Verma",
                "read_only_auditor",
                "Delhi,IN",
                False,
            ),
        ]

        user_map = {}
        for email, pwd, name, role_code, loc, is_super in demo_users:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "full_name": name,
                    "preferred_location": loc,
                    "region": loc.split(",")[0],
                    "is_email_verified": True,
                    "is_staff": is_super or role_code == "admin",
                    "is_superuser": is_super,
                    "farming_experience_years": 10 if role_code == "farmer" else 6,
                    "primary_crops": ["Tomato", "Rice", "Wheat"],
                },
            )
            if created:
                user.set_password(pwd)
                user.save()
            role_obj = Role.objects.get(code=role_code)
            UserRoleAssignment.objects.get_or_create(user=user, role=role_obj)
            user_map[role_code] = user

        # 2. Master Crops & Varieties
        crops_data = [
            ("Rice", "Oryza sativa", "Cereal", 125, ["Basmati 370", "IR-64"]),
            ("Wheat", "Triticum aestivum", "Cereal", 120, ["HD-2967", "Lok-1"]),
            ("Maize", "Zea mays", "Cereal", 105, ["DHM-117", "Pioneer 3396"]),
            ("Cotton", "Gossypium hirsutum", "Fiber", 160, ["Suraj", "Bt-Bunny"]),
            ("Tomato", "Solanum lycopersicum", "Vegetable", 90, ["Arka Rakshak", "Pusa Ruby"]),
            ("Potato", "Solanum tuberosum", "Tuber", 100, ["Kufri Jyoti", "Kufri Bahar"]),
            ("Chilli", "Capsicum annuum", "Spice", 130, ["Guntur Sannam", "Teja"]),
            ("Groundnut", "Arachis hypogaea", "Oilseed", 110, ["TAG-24", "GG-20"]),
            ("Soybean", "Glycine max", "Oilseed", 100, ["JS-335", "MACS-1188"]),
            ("Sugarcane", "Saccharum officinarum", "Cash Crop", 320, ["Co-86032", "CoM-0265"]),
        ]
        crop_map = {}
        for name, sci, cat, dur, varieties in crops_data:
            crop, _ = Crop.objects.get_or_create(
                name=name,
                defaults={"scientific_name": sci, "category": cat, "typical_duration_days": dur},
            )
            crop_map[name] = crop
            for v in varieties:
                CropVariety.objects.get_or_create(crop=crop, name=v)

        # 3. Sample Farm, Fields, CropCycles, Soil & Irrigation for Farmer
        farmer = user_map["farmer"]
        farm, _ = Farm.objects.get_or_create(
            owner=farmer,
            name="Green Valley Sahyadri Farm",
            defaults={
                "location_name": "Baramati, Pune",
                "region": "Western Maharashtra",
                "country": "India",
                "latitude": 18.1516,
                "longitude": 74.5777,
                "total_area": 12.5,
                "area_unit": "hectares",
                "water_availability": "moderate",
                "description": "Irrigated mixed horticulture and cereal farm.",
            },
        )
        field1, _ = Field.objects.get_or_create(
            farm=farm,
            name="North Plot A",
            defaults={
                "area": 5.0,
                "area_unit": "hectares",
                "soil_type": "loam",
                "irrigation_method": "drip",
                "ph_level": 6.7,
            },
        )
        field2, _ = Field.objects.get_or_create(
            farm=farm,
            name="East Terrace B",
            defaults={
                "area": 4.5,
                "area_unit": "hectares",
                "soil_type": "black_cotton",
                "irrigation_method": "sprinkler",
                "ph_level": 7.1,
            },
        )

        CropCycle.objects.get_or_create(
            field=field1,
            crop=crop_map["Tomato"],
            sowing_date=date.today() - timedelta(days=45),
            defaults={
                "expected_harvest_date": date.today() + timedelta(days=45),
                "growth_stage": "flowering",
                "status": "active",
                "expected_yield_kg": 135000,
            },
        )
        CropCycle.objects.get_or_create(
            field=field2,
            crop=crop_map["Wheat"],
            sowing_date=date.today() - timedelta(days=35),
            defaults={
                "expected_harvest_date": date.today() + timedelta(days=85),
                "growth_stage": "vegetative",
                "status": "active",
                "expected_yield_kg": 16200,
            },
        )

        SoilRecord.objects.get_or_create(
            field=field1,
            recorded_date=date.today() - timedelta(days=10),
            defaults={
                "ph": 6.7,
                "nitrogen_ppm": 115.0,
                "phosphorus_ppm": 48.0,
                "potassium_ppm": 88.0,
                "organic_matter_pct": 2.4,
                "moisture_pct": 38.0,
            },
        )
        IrrigationRecord.objects.get_or_create(
            field=field1,
            irrigation_date=date.today() - timedelta(days=2),
            defaults={"method": "drip", "duration_minutes": 90, "water_volume_liters": 4200.0},
        )
        FieldInspection.objects.get_or_create(
            field=field1,
            inspection_date=date.today() - timedelta(days=3),
            defaults={
                "inspector": user_map["field_officer"],
                "crop_health_status": "good",
                "observations": "Uniform canopy growth; minor lower-leaf yellowing near border.",
                "recommendations_note": "Maintain drip schedule and monitor lower foliage.",
            },
        )

        # 4. Disease Categories & Knowledge Base
        for cat_name in ["Fungal", "Bacterial", "Viral", "Healthy"]:
            DiseaseCategory.objects.get_or_create(name=cat_name)

        kb_entries = [
            (
                "Early Blight",
                "Alternaria solani",
                ["Tomato", "Potato"],
                "Dark brown concentric ring lesions ('target spots') on older lower leaves, with yellow halos.",
                "Fungal pathogen Alternaria solani surviving in infected plant debris and soil.",
                "Warm temperatures (24-29°C) combined with high humidity or frequent overhead irrigation.",
                "Remove infected lower leaves promptly. Avoid overhead watering. Use certified disease-free seed. Maintain adequate potassium nutrition.",
                "Practice 3-year crop rotation with non-solanaceous crops and mulch soil to prevent rain splash.",
                "Apply Trichoderma viride or Bacillus subtilis bio-fungicide preventively.",
                "Combine resistant cultivars, field sanitation, drip irrigation, and threshold-based scouting.",
            ),
            (
                "Late Blight",
                "Phytophthora infestans",
                ["Tomato", "Potato"],
                "Water-soaked pale green to dark brown lesions on leaves and stems with white mold growth on undersides.",
                "Oomycete pathogen Phytophthora infestans spread rapidly by windborne sporangia.",
                "Cool, wet, humid weather (15-22°C, RH > 85%).",
                "Destroy volunteer potato/tomato plants. Ensure wide row spacing for airflow. Monitor weather alerts during cool wet spells.",
                "Use certified seed tubers and avoid planting in poorly drained low-lying plots.",
                "Preventive copper-free bio-protectants or antagonistic Bacillus strains per local extension guidance.",
                "Early weather-triggered scouting and rapid roguing of initial infection foci.",
            ),
            (
                "Rice Blast",
                "Magnaporthe oryzae",
                ["Rice"],
                "Diamond-shaped or spindle-shaped lesions with gray centers and brown margins on leaves and panicle necks.",
                "Fungal pathogen Magnaporthe oryzae.",
                "High humidity (>85%), prolonged leaf wetness, and excessive nitrogen fertilization.",
                "Avoid excessive nitrogen application. Maintain balanced potassium and silicon nutrition. Use blast-tolerant varieties.",
                "Flood management without prolonged drought stress; destroy infected rice stubble.",
                "Pseudomonas fluorescens seed treatment and foliar bio-control per extension guidelines.",
                "Integrated resistant cultivars, split nitrogen dosing, and regular panicle inspection.",
            ),
            (
                "Leaf Rust",
                "Puccinia triticina",
                ["Wheat"],
                "Small, circular, orange-brown pustules scattered primarily on upper leaf surfaces.",
                "Fungal rust pathogen Puccinia triticina.",
                "Moderate temperatures (18-25°C) with morning dew.",
                "Plant rust-resistant wheat varieties. Eliminate volunteer wheat during off-season.",
                "Timely sowing to escape peak spore load and balanced NPK fertilization.",
                "Sulfur-free biological antagonists and resistant cultivar mixtures.",
                "Monitor regional rust alerts and scout flag leaves weekly.",
            ),
            (
                "Northern Leaf Blight",
                "Exserohilum turcicum",
                ["Maize"],
                "Long, elliptical, grayish-green to tan cigar-shaped lesions on leaves.",
                "Fungal pathogen Exserohilum turcicum overwintering in maize residue.",
                "Moderate temperatures (18-27°C) and heavy dew.",
                "Rotate maize with legumes or oilseeds. Incorporate or remove infected crop residue.",
                "Select hybrids with strong Northern Leaf Blight tolerance.",
                "Trichoderma harzianum soil/residue treatment.",
                "Combine tolerant hybrids, residue management, and early-tasseling scouting.",
            ),
        ]
        for (
            d_name,
            sci,
            crops_list,
            symp,
            causes,
            cond,
            prev,
            cult,
            bio,
            ipm,
        ) in kb_entries:
            DiseaseKnowledgeBase.objects.get_or_create(
                disease_name=d_name,
                defaults={
                    "scientific_name": sci,
                    "affected_crops": crops_list,
                    "symptoms": symp,
                    "possible_causes": causes,
                    "favorable_conditions": cond,
                    "preventive_measures": prev,
                    "cultural_practices": cult,
                    "biological_controls": bio,
                    "ipm_recommendations": ipm,
                    "references": ["ICAR Crop Protection Guidelines", "FAO IPM Manual"],
                },
            )

        # 5. Knowledge Center Articles & FAQs
        articles = [
            (
                "Integrated Pest & Disease Management for Tomato",
                "ipm-tomato-guide",
                "cultivation_guide",
                "Tomato",
                "Early Blight",
                "Western Maharashtra",
                "Kharif / Rabi",
                "Step-by-step field hygiene, drip irrigation, and scouting practices for healthy tomato production.",
                "Healthy tomato cultivation relies on clean nursery seedlings, raised beds with mulch, drip irrigation to keep foliage dry, and weekly inspection of lower leaves for Alternaria or Phytophthora symptoms.",
            ),
            (
                "Monsoon Weather Preparedness for Cereal Crops",
                "monsoon-weather-cereal-prep",
                "weather_guidance",
                "Rice",
                "Rice Blast",
                "All Regions",
                "Kharif",
                "How to interpret rainfall probability and humidity alerts to prevent fungal outbreaks.",
                "When relative humidity stays above 85% for 48+ hours, avoid top-dressing excess nitrogen and inspect field drainage channels to prevent standing water stress.",
            ),
        ]
        for title, slug, cat, crop_n, dis_n, reg, seas, summ, cont in articles:
            KnowledgeArticle.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "category": cat,
                    "crop_name": crop_n,
                    "disease_name": dis_n,
                    "region": reg,
                    "season": seas,
                    "summary": summ,
                    "content": cont,
                    "author": user_map["agricultural_expert"],
                },
            )

        FAQItem.objects.get_or_create(
            question="How accurate is CropGuard's AI disease screening?",
            defaults={
                "answer": "CropGuard's AI provides confidence-scored screening to help prioritize scouting. Low-confidence results are flagged as Uncertain and can be escalated to an Agricultural Expert for confirmation.",
                "category": "disease_detection",
                "display_order": 1,
            },
        )
        FAQItem.objects.get_or_create(
            question="Does CropGuard prescribe chemical pesticide dosages?",
            defaults={
                "answer": "No. For safety and regulatory compliance, CropGuard emphasizes cultural, biological, and IPM preventive practices and never generates unverified chemical dosages.",
                "category": "safety",
                "display_order": 2,
            },
        )

        # 6. Register MLModelVersion records from artifacts
        d_meta = get_disease_model_metadata()
        if d_meta:
            MLModelVersion.objects.update_or_create(
                name=d_meta["model_name"],
                version=d_meta["model_version"],
                defaults={
                    "model_type": "disease_classification",
                    "architecture": d_meta["architecture"],
                    "training_dataset": d_meta["training_dataset"],
                    "trained_at": timezone.now(),
                    "metrics": d_meta["metrics"],
                    "supported_classes": d_meta["classes"],
                    "known_limitations": d_meta["known_limitations"],
                    "is_active": True,
                },
            )
        y_meta = get_yield_model_metadata()
        if y_meta:
            MLModelVersion.objects.update_or_create(
                name=y_meta["model_name"],
                version=y_meta["model_version"],
                defaults={
                    "model_type": "yield_prediction",
                    "architecture": y_meta["selected_algorithm"],
                    "training_dataset": "CropGuard Agronomic Yield Dataset (2,400 samples)",
                    "trained_at": timezone.now(),
                    "metrics": y_meta["metrics"],
                    "supported_classes": y_meta["supported_crops"],
                    "known_limitations": y_meta["known_limitations"],
                    "is_active": True,
                },
            )

        SystemSetting.objects.get_or_create(
            key="ml_confidence_threshold",
            defaults={
                "value": {"threshold": 0.55},
                "description": "Minimum confidence before flagging Uncertain",
            },
        )

        self.stdout.write(self.style.SUCCESS("CropGuard database seeded successfully!"))
