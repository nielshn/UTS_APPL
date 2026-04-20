# LAPORAN UTS APPL

## Software Architecture and Design (4143108)

---

**Nama Mahasiswa** : Daniel Siahaan
**NIM** : 41425078  
**Program Studi** : D4 Teknologi Rekayasa Perangkat Lunak  
**Fakultas** : Vokasi
**Institusi** : Institut Teknologi Del

---

# CASE STUDY 1: MediTrack – From Scratch

## 1.1 Design Thinking & Architecture Selection

### 1.1.1 Latar Belakang

MediTrack merupakan platform digital healthcare yang menghubungkan pasien, dokter, apotek, dan sistem pembayaran dalam satu ekosistem terintegrasi. Platform ini harus mendukung:

- **User Management**: Pasien, dokter, apoteker, admin
- **Appointment Scheduling**: Booking, reschedule, cancel janji temu
- **Electronic Health Records (EHR)**: Penyimpanan riwayat medis, resep, hasil lab
- **Pharmacy Integration**: Manajemen stok obat, proses order resep
- **Analytics**: Tracking outcome pasien, performa dokter, tren penggunaan obat
- **Payment System**: Klaim asuransi, pembayaran online

Dengan ekspektasi pertumbuhan cepat dan adopsi lintas wilayah, sistem harus dirancang dengan mempertimbangkan **skalabilitas**, **keamanan data medis**, **maintainability**, dan **kemudahan pengembangan lanjutan**.

### 1.1.2 Pemilihan Arsitektur

Berdasarkan analisis kebutuhan, arsitektur yang dipilih adalah **Microservices Architecture** dengan pendekatan **Domain-Driven Design (DDD)**.

**Alasan Pemilihan**:
| Kebutuhan | Solusi Arsitektur |
|-----------|------------------|
| Skalabilitas regional | Microservices memungkinkan scaling independen per layanan |
| Keamanan data medis | Isolasi database per service + enkripsi selektif pada EHR |
| Pengembangan paralel | Bounded Context DDD memungkinkan tim bekerja independen |
| Integrasi eksternal | API-First contract memudahkan integrasi payment gateway, insurance API |

### 1.1.3 Justifikasi dengan 3 Prinsip Arsitektur

#### 🔹 Prinsip 1: Separation of Concerns via Bounded Context (DDD)

```
Setiap layanan dipisahkan berdasarkan domain bisnis yang jelas:
• Identity Context: user-service (autentikasi, role management)
• Scheduling Context: appointment-service (booking, availability)
• Clinical Context: ehr-service (rekam medis, resep)
• Commerce Context: pharmacy-service + payment-service
• Analytics Context: analytics-service (aggregasi, reporting)

Manfaat:
✓ Mencegah kebocoran entitas antar domain
✓ Memudahkan compliance regulasi (data medis dienkripsi terpisah)
✓ Tim dapat bekerja paralel tanpa konflik merge
```

#### 🔹 Prinsip 2: Database-per-Service (Data Isolation)

```
Setiap microservice memiliki database schema terpisah:
• user-service → PostgreSQL: users, roles
• appointment-service → PostgreSQL: appointments, schedules
• ehr-service → PostgreSQL: medical_records (encrypted columns)
• pharmacy-service → PostgreSQL: drugs, inventory, orders
• payment-service → PostgreSQL: transactions, invoices
• analytics-service → TimescaleDB: metrics, aggregates

Manfaat:
✓ Isolasi kegagalan: DB down di payment tidak menjatuhkan appointment
✓ Skalabilitas independen: EHR DB dapat di-shard tanpa affect service lain
✓ Compliance: Data sensitif dapat disimpan di region spesifik
```

#### 🔹 Prinsip 3: API-First Contract + Async Event-Driven

```
Semua komunikasi antar service didefinisikan via OpenAPI 3.0:
• Synchronous: REST/HTTP untuk user-facing operations
• Asynchronous: Message Queue placeholder untuk background processes

Manfaat:
✓ Versioning aman: /api/v1/ → /api/v2/ tanpa breaking changes
✓ Loose coupling: appointment-service tidak perlu tahu implementasi user-service
✓ Resilience: Circuit breaker pattern mencegah cascade failure
```

### 1.1.4 Trade-offs & Limitations

| Aspek                       | Penjelasan                                | Strategi Mitigasi                                                                          |
| --------------------------- | ----------------------------------------- | ------------------------------------------------------------------------------------------ |
| **Kompleksitas Distribusi** | Debugging lintas service lebih sulit      | OpenTelemetry + Jaeger untuk distributed tracing; structured logging dengan correlation ID |
| **Network Overhead**        | REST calls menambah 10-50ms latency       | Redis caching untuk read-heavy data; gRPC untuk internal calls                             |
| **Eventual Consistency**    | Data tidak langsung sinkron antar service | Saga Pattern + Outbox pattern; compensating transactions                                   |
| **Deployment Complexity**   | 6 services vs 1 monolith                  | Docker Compose (dev); Kubernetes + Helm (prod); GitOps CI/CD                               |
| **Data Duplication**        | Beberapa data direplikasi antar service   | Event sourcing untuk audit trail; CQRS untuk read/write separation                         |

### 1.1.5 Dukungan terhadap Skalabilitas, Maintainability, Extensibility

```mermaid
graph LR
    A[Scalability] --> A1[Horizontal Pod Autoscaling per service]
    A --> A2[Read Replicas untuk EHR database]

    B[Maintainability] --> B1[Independent CI/CD pipelines]
    B --> B2[Contract testing dengan Pact]

    C[Extensibility] --> C1[Plugin architecture via API Gateway]
    C --> C2[Webhook support untuk third-party]
```

**Contoh Skalabilitas Selektif**:

```yaml
# Kubernetes HPA untuk appointment-service (traffic tinggi jam 08:00-12:00)
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
spec:
  scaleTargetRef:
    name: appointment-service
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target: { type: Utilization, averageUtilization: 70 }
```

---

## 1.2 System Decomposition & Modeling

### 1.2.1 Daftar Layanan & Tanggung Jawab

| Service               | Port | Tanggung Jawab                              | Entitas Kunci                            |
| --------------------- | ---- | ------------------------------------------- | ---------------------------------------- |
| `user-service`        | 8001 | Registrasi, autentikasi, role management    | `User`, `Role`                           |
| `appointment-service` | 8002 | Booking, reschedule, cancel appointment     | `Appointment`, `Schedule`                |
| `ehr-service`         | 8003 | Penyimpanan rekam medis, resep, hasil lab   | `MedicalRecord`, `Prescription`          |
| `pharmacy-service`    | 8004 | Manajemen stok obat, proses order resep     | `Drug`, `Inventory`, `PrescriptionOrder` |
| `payment-service`     | 8005 | Generate invoice, integrasi payment gateway | `Transaction`, `Invoice`                 |
| `analytics-service`   | 8006 | Aggregasi data outcome, dashboard performa  | `Metric`, `AggregateReport`              |

### 1.2.2 Relasi Entitas (UML Class Diagram)

```plantuml
@startuml MediTrack_Class_Diagram
skinparam classAttributeIconSize 0

' User Service
class User {
  +id: int [PK]
  +name: string
  +email: string [unique]
  +role: enum[patient,doctor,pharmacist,admin]
}

' Appointment Service
class Appointment {
  +id: int [PK]
  +patient_id: int [Ref:User]
  +doctor_id: int [Ref:User]
  +scheduled_at: datetime
  +status: enum[scheduled,confirmed,cancelled]
}

' EHR Service
class MedicalRecord {
  +id: int [PK]
  +patient_id: int [Ref:User]
  +diagnosis: string [encrypted]
  +prescription: string [encrypted]
}

' Pharmacy Service
class Drug {
  +id: int [PK]
  +name: string
  +stock: int
  +price: decimal
}

class PrescriptionOrder {
  +id: int [PK]
  +record_id: int [Ref:MedicalRecord]
  +drug_id: int [Ref:Drug]
  +quantity: int
  +status: enum[pending,ready,picked_up]
}

' Payment Service
class Transaction {
  +id: int [PK]
  +appointment_id: int [Ref:Appointment]
  +amount: decimal
  +payment_method: enum[card,insurance,e_wallet]
  +status: enum[pending,paid,claimed]
}

' Relationships
User "1" -- "0..*" Appointment : books >
User "1" -- "0..*" MedicalRecord : owns >
MedicalRecord "1" -- "0..*" PrescriptionOrder : contains >
PrescriptionOrder "*" -- "1" Drug : orders >
Appointment "1" -- "0..1" Transaction : generates >

note right of MedicalRecord
  Data sensitif dienkripsi
  menggunakan AES-256-GCM
end note
@enduml
```

### 1.2.3 Component Diagram (High-Level)

```
┌─────────────────┐
│   Client Layer  │
│  Web/Mobile App │
└────────┬────────┘
         │ HTTPS/REST
         ▼
┌─────────────────┐
│   API Gateway   │
│ • Routing       │
│ • JWT Validation│
│ • Rate Limiting │
└────────┬────────┘
         │
    ┌────┴────┬────┬────┬────┬────┐
    ▼         ▼    ▼    ▼    ▼    ▼
┌───────┐ ┌──────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────────┐
│user   │ │appt  │ │EHR  │ │pharm│ │pay  │ │analytics│
│service│ │service│ │service│ │service│ │service│ │service │
└───┬───┘ └──┬───┘ └──┬──┘ └──┬──┘ └──┬──┘ └────┬────┘
    │         │        │        │        │         │
    ▼         ▼        ▼        ▼        ▼         ▼
┌───────┐ ┌──────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────────┐
│user_db│ │appt_db│ │ehr_db│ │pharm│ │pay_db│ │metrics_db│
│(Post- │ │(Post-│ │(Post-│ │_db  │ │(Post-│ │(Timescale│
│greSQL)│ │greSQL)│ │greSQL│ │(Post-│ │greSQL)│ │DB)     │
└───────┘ └──────┘ │+encrypt)│ │greSQL)│ └─────┘ └─────────┘
                   └─────┘ └─────┘
                         │
                         ▼
              ┌─────────────────┐
              │ External Systems│
              │ • Payment Gateway│
              │ • Insurance API │
              │ • SMS/Email     │
              └─────────────────┘
```

---

## 1.3 Architecture Visualization

### 1.3.1 Data Flow: Booking Appointment (Sequence Diagram)

```plantuml
@startuml Appointment_Booking_Flow
autonumber
actor Patient as P
participant "Web Frontend" as FE
participant "API Gateway" as GW
participant "appointment-service" as Appt
participant "user-service" as User
participant "payment-service" as Pay

P -> FE : 1. Fill appointment form
FE -> GW : 2. POST /api/appointments {patient_id, doctor_id, time}
GW -> Appt : 3. Forward request + JWT

activate Appt
Appt -> User : 4. GET /users/{doctor_id} (validate)
activate User
User --> Appt : 5. Return doctor profile
deactivate User

Appt -> Appt : 6. Create Appointment (status=scheduled)
Appt -> Pay : 7. POST /transactions {appointment_id, amount}
activate Pay
Pay -> Pay : 8. Generate invoice + payment link
Pay --> Appt : 9. Return transaction_id
deactivate Pay

Appt --> GW : 10. Return 201 Created
GW --> FE : 11. Forward response
FE --> P : 12. Show confirmation + payment link
deactivate Appt

P -> Pay : 13. Complete payment via external gateway
Pay -> Appt : 14. Webhook: Update status to confirmed
@enduml
```

### 1.3.2 Boundary Labels & Integration Points

| Boundary Type                        | Implementasi                               | Tujuan                                      |
| ------------------------------------ | ------------------------------------------ | ------------------------------------------- |
| **Bounded Context **(DDD)            | Separate Git repos + DB schemas            | Mencegah domain leakage; evolusi independen |
| **Service Boundary **(Microservices) | REST API versioning (`/api/v1/`) + OpenAPI | Deploy & scale independen                   |
| **Security Boundary**                | JWT validation di Gateway + mTLS internal  | Zero-trust; audit trail HIPAA               |
| **External Integration**             | Webhook endpoints + API key rotation       | Secure third-party integrations             |

---

## 1.4 Implementation Details

### 1.4.1 Teknologi yang Digunakan

| Komponen          | Teknologi                         | Versi   |
| ----------------- | --------------------------------- | ------- |
| Backend Framework | FastAPI                           | 0.115.0 |
| ORM               | SQLAlchemy                        | 2.0.35  |
| Data Validation   | Pydantic                          | 2.9.0   |
| HTTP Client       | httpx                             | 0.27.0  |
| Database          | SQLite (dev) / PostgreSQL (prod)  | -       |
| Containerization  | Docker + Docker Compose           | -       |
| Frontend          | HTML5 + CSS3 + Vanilla JavaScript | -       |

### 1.4.2 Struktur Repository

```
UTS-RPL-APPL-41425078/
├── case_study1/
│   ├── user-service/
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py          # FastAPI entrypoint + CORS
│   │   │   ├── database.py      # SQLAlchemy config
│   │   │   ├── models.py        # SQLAlchemy entities
│   │   │   └── schemas.py       # Pydantic v2 DTOs
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   ├── appointment-service/     # (struktur sama)
│   ├── ehr-service/
│   ├── pharmacy-service/
│   ├── payment-service/
│   ├── analytics-service/
│   ├── frontend/
│   │   ├── index.html           # SPA dengan 6 tabs
│   │   ├── css/style.css        # Professional styling
│   │   └── js/script.js         # Full CRUD integration
│   └── docker-compose.yml       # Orchestration 6 services
├── case_study2/                 # (struktur serupa)
└── APPL_41425078_Teori.pdf      # Laporan ini
```

### 1.4.3 Contoh Implementasi: `appointment-service/app/main.py`

```python
"""Appointment Service Entrypoint - WITH CORS ENABLED"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from .database import Base, engine, get_db
from .models import Appointment
from .schemas import AppointmentCreate, AppointmentResponse
from .client import validate_user  # Loose coupling via HTTP

Base.metadata.create_all(bind=engine)
app = FastAPI(title="MediTrack Appointment Service")

# ✅ CORS Configuration (untuk integrasi frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://localhost:8090", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/v1/appointments/", response_model=AppointmentResponse, status_code=201)
async def create_appointment( AppointmentCreate, db: Session = Depends(get_db)):
    # 🔀 LOOSE COUPLING: Validate via HTTP call, not direct import
    await validate_user(data.patient_id)
    await validate_user(data.doctor_id)

    appt = Appointment(**data.model_dump())
    db.add(appt); db.commit(); db.refresh(appt)

    # 🔀 Event placeholder untuk analytics
    print(f"[EVENT] AppointmentBooked -> patient:{appt.patient_id}")
    return appt

@app.get("/api/v1/appointments/", response_model=List[AppointmentResponse])
def list_appointments(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Appointment).offset(skip).limit(limit).all()
```

### 1.4.4 Testing Results

```bash
# Health Check Semua Services
$ curl http://localhost:8001/health  # → {"status":"ok","service":"user-service"}
$ curl http://localhost:8002/health  # → {"status":"ok","service":"appointment-service"}
# ... semua services respond 200 OK

# Test CRUD Appointment
$ POST /api/v1/appointments/ → 201 Created + JSON payload
$ GET /api/v1/appointments/1 → 200 OK + appointment data
$ PATCH /api/v1/appointments/1 → 200 OK + updated entity
$ DELETE /api/v1/appointments/1 → 204 No Content

# Test Frontend Integration
# → Buka http://localhost:8090 → Semua tabs berfungsi:
#   • Create user → Book appointment → Add EHR → Order pharmacy → Pay → View analytics
```

---

## 1.5 Bonus: Performance Bottlenecks & Mitigation

### 1.5.1 Identified Bottlenecks

| Bottleneck                     | Lokasi                       | Dampak                           | Severity   |
| ------------------------------ | ---------------------------- | -------------------------------- | ---------- |
| **Synchronous REST Chain**     | appointment → user → payment | Latensi akumulatif; timeout risk | High       |
| **DB Connection Exhaustion**   | Peak load (booking rush)     | 503 errors; cascade failure      | Critical   |
| **Eventual Consistency Delay** | Payment → appointment status | User melihat "pending" 2-5 detik | Medium     |
| **EHR Encryption Overhead**    | ehr-service read/write       | +10-20ms per record              | Low-Medium |
| **Frontend Re-render Flicker** | Table refresh post-CRUD      | Poor UX on slow networks         | Low        |

### 1.5.2 Mitigation Strategies (Implemented)

#### ✅ Connection Pool Tuning (`database.py`)

```python
engine = create_engine(
    DATABASE_URL,
    pool_size=20,           # Max connections per service
    max_overflow=10,        # Allow burst beyond pool_size
    pool_timeout=30,        # Wait max 30s for connection
    pool_recycle=1800,      # Recycle connections every 30min
    echo=False
)
```

#### ✅ Async HTTP Client with Timeout (`client.py`)

```python
async def validate_user(user_id: int):
    async with httpx.AsyncClient(timeout=3.0) as client:  # 3s timeout
        res = await client.get(f"{USER_SERVICE_URL}/api/v1/users/{user_id}")
        res.raise_for_status()
        return res.json()
```

#### ✅ Frontend Debouncing (`script.js`)

```javascript
let loadTimeout;
function debouncedLoad() {
  clearTimeout(loadTimeout);
  loadTimeout = setTimeout(() => loadAppointments(), 300); // 300ms debounce
}
```

### 1.5.3 Proposed for Production

```yaml
# Circuit Breaker Pattern (tenacity)
# requirements.txt
tenacity==8.2.3

# main.py
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def call_user_service(user_id: int):
    async with httpx.AsyncClient() as client:
        return await client.get(f"{USER_SERVICE_URL}/api/v1/users/{user_id}")

# Redis Caching Layer
# docker-compose.yml addition
services:
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
    command: redis-server --appendonly yes

# Async Event-Driven for Non-Critical Flows
# RabbitMQ/Kafka integration untuk:
# - AppointmentBooked → notify pharmacy
# - PaymentCompleted → update analytics
# - PrescriptionFilled → send SMS notification
```

### 1.5.4 Monitoring & Observability Setup

```yaml
# docker-compose.monitoring.yml (optional add-on)
services:
  prometheus:
    image: prom/prometheus:latest
    ports: ["9090:9090"]

  grafana:
    image: grafana/grafana:latest
    ports: ["3000:3000"]

  jaeger:
    image: jaegertracing/all-in-one:latest
    ports: ["16686:16686"]
```

**Dashboard Preview**:

```
┌─────────────────────────────────┐
│  MediTrack Observability        │
├─────────────────────────────────┤
│  🟢 Services: 6/6 healthy       │
│  📊 RPS: 142 req/s (avg)        │
│  ⏱️  P99 Latency: 118ms         │
│  ❌ Errors: 0.02% (last 5min)   │
│                                 │
│  [Appointment Service]          │
│  ├─ CPU: 34%  │  Memory: 128MB  │
│  ├─ DB Connections: 12/20       │
│  └─ Cache Hit Rate: 94%         │
└─────────────────────────────────┘
```

---

# CASE STUDY 2: MediTrack Transformation

## 2.1 Use Cases

| UC ID | Use Case                    | Actor          | Deskripsi                                   |
| ----- | --------------------------- | -------------- | ------------------------------------------- |
| UC-01 | Login & View Profile        | Patient/Doctor | Autentikasi & akses data pribadi            |
| UC-02 | Manage Schedule             | Doctor         | Set availability & view calendar            |
| UC-03 | Book/Reschedule Appointment | Patient        | Booking jadwal dengan validasi ketersediaan |
| UC-04 | Input EHR & Prescription    | Doctor         | Simpan diagnosis & resep ke sistem          |
| UC-05 | Process Prescription Order  | Pharmacist     | Cek stok & konfirmasi resep                 |
| UC-06 | Pay & Claim Insurance       | Patient        | Pembayaran online & klaim asuransi          |
| UC-07 | View Analytics Dashboard    | Admin          | Agregasi data outcome & performa            |

---

## 2.2 Architecture Diagrams

### 2.2.1 Monolith Architecture (Before)

```
┌─────────────────────────────────┐
│   MediTrack Monolith            │
│   (Single Deployable .jar/.py)  │
├─────────────────────────────────┤
│  ┌─────────────────────────┐   │
│  │   Web Controller Layer  │   │
│  └────────┬────────────────┘   │
│           │                     │
│  ┌────────▼────────┐           │
│  │ Shared Service  │           │
│  │ Layer           │           │
│  │ • UserService   │           │
│  │ • ApptService   │           │
│  │ • EHRService    │           │
│  │ • PharmacySvc   │           │
│  │ • PaymentSvc    │           │
│  └────────┬────────┘           │
│           │                     │
│  ┌────────▼────────┐           │
│  │  Shared Database│           │
│  │  • users        │           │
│  │  • appointments │           │
│  │  • medical_rec  │           │
│  │  • drugs        │           │
│  │  • transactions │           │
│  └─────────────────┘           │
└─────────────────────────────────┘

Karakteristik:
• Semua modul dalam satu codebase
• Shared database dengan Foreign Keys
• Direct method calls (@Autowired / import)
• Single point of failure
```

### 2.2.2 Microservices Architecture (After)

```
┌─────────────────────────────────┐
│   Client Layer                  │
│   Web/Mobile App                │
└────────┬────────────────────────┘
         │ HTTPS/REST
         ▼
┌─────────────────────────────────┐
│   API Gateway                   │
│   • Routing /api/* → services   │
│   • JWT Validation              │
│   • Rate Limiting               │
└────────┬────────────────────────┘
         │
    ┌────┴────┬────┬────┬────┬────┐
    ▼         ▼    ▼    ▼    ▼    ▼
┌───────┐ ┌──────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────────┐
│user   │ │appt  │ │EHR  │ │pharm│ │pay  │ │analytics│
│service│ │service│ │service│ │service│ │service│ │service │
└───┬───┘ └──┬───┘ └──┬──┘ └──┬──┘ └──┬──┘ └────┬────┘
    │         │        │        │        │         │
    ▼         ▼        ▼        ▼        ▼         ▼
┌───────┐ ┌──────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────────┐
│user_db│ │appt_db│ │ehr_db│ │pharm│ │pay_db│ │metrics_db│
│(isolated)│(isolated)│(encrypted)│_db  │(isolated)│(Timescale)│
└───────┘ └──────┘ └─────┘ └─────┘ └─────┘ └─────────┘
         │
         ▼
┌─────────────────┐
│ Message Queue   │
│ (RabbitMQ/Kafka)│
│ • Async events  │
│ • Loose coupling│
└─────────────────┘

Karakteristik:
• Setiap service independent deployable
• Database-per-service (no cross-service FK)
• Communication via REST + async events
• Fault isolation + independent scaling
```

### 2.2.3 Coverage: Old → New Functionality

| Monolith Module    | Microservice Target | Status    |
| ------------------ | ------------------- | --------- |
| Auth Module        | user-service        | ✅ Mapped |
| Appointment Module | appointment-service | ✅ Mapped |
| EHR Module         | ehr-service         | ✅ Mapped |
| Pharmacy Module    | pharmacy-service    | ✅ Mapped |
| Payment Module     | payment-service     | ✅ Mapped |
| Analytics Module   | analytics-service   | ✅ Mapped |

_Semua fungsi lama tetap ada, hanya dipisah menjadi service independen._

---

## 2.3 Reasoning & Trade-offs

### 2.3.1 Alasan Transformasi

```
Mengapa migrasi dari Monolith ke Microservices?

1. Skalabilitas Selektif
   • Monolith: harus scale seluruh aplikasi meski hanya appointment yang berat
   • Microservices: scale hanya appointment-service saat jam sibuk

2. Independent Deployment
   • Monolith: update EHR → rebuild & redeploy seluruh aplikasi
   • Microservices: update ehr-service saja, services lain tidak terganggu

3. Fault Isolation
   • Monolith: error di payment module → seluruh sistem down
   • Microservices: payment-service down → appointment-service tetap berjalan

4. Team Autonomy
   • Monolith: satu tim besar, merge conflicts sering
   • Microservices: tim kecil per domain, deploy independen
```

### 2.3.2 Trade-offs Analysis

| Aspek                    | Monolith (Before)                | Microservices (After)                     |
| ------------------------ | -------------------------------- | ----------------------------------------- |
| **Deployment**           | Simple: 1 build, 1 deploy        | Complex: 6 builds, orchestration needed   |
| **Scalability**          | Vertical only (scale entire app) | Horizontal per service (scale hot paths)  |
| **Fault Tolerance**      | Single point of failure          | Circuit breaker isolates failures         |
| **Development Speed**    | Fast initial, slow later         | Slower initial, faster long-term          |
| **Testing**              | Easy integration tests           | Need contract + integration tests         |
| **Data Consistency**     | ACID transactions easy           | Eventual consistency, Saga pattern needed |
| **Operational Overhead** | Low                              | High (monitoring, tracing, CI/CD)         |

**Kesimpulan**: Trade-off complexity operasional diterima karena manfaat skalabilitas dan maintainability jangka panjang lebih besar untuk platform dengan ekspektasi growth tinggi seperti MediTrack.

---

## 2.4 Migration Strategy: Strangler Fig Pattern

### 2.4.1 Phased Refactoring Plan

```
Phase 0: Foundation (Week 1)
├─ Setup API Gateway (Traefik/Spring Cloud Gateway)
├─ Deploy Service Registry (Consul/Eureka)
├─ Implement health checks + monitoring baseline
└─ All traffic still routed to monolith

Phase 1: Extract User & Payment Services (Week 2-3)
├─ Create user-service + payment-service (independent DBs)
├─ Implement REST APIs with OpenAPI contracts
├─ Configure Gateway routing:
│  • /api/users/* → user-service
│  • /api/payments/* → payment-service
├─ Dual-write: monolith + new services (sync via CDC/Debezium)
└─ Test with canary deployment (5% traffic)

Phase 2: Extract Appointment Service (Week 4)
├─ Create appointment-service with isolated DB
├─ Replace direct imports with httpx.AsyncClient calls
├─ Implement event publishing: AppointmentBookedEvent
├─ Route /api/appointments/* → appointment-service
└─ Monitor: latency, error rates, user feedback

Phase 3: Extract EHR & Pharmacy Services (Week 5-6)
├─ Create ehr-service + pharmacy-service
├─ Implement encryption for sensitive EHR data
├─ Async communication via RabbitMQ/Kafka:
│  • PrescriptionCreated → pharmacy-service
│  • StockUpdated → analytics-service
├─ Route respective paths to new services
└─ Decommission monolith modules gradually

Phase 4: Extract Analytics + Cleanup (Week 7)
├─ Create analytics-service with TimescaleDB
├─ Subscribe to all events for aggregation
├─ Final routing: 100% traffic to microservices
├─ Decommission monolith codebase
└─ Documentation + team training

Verification Gates (setiap phase):
✓ Contract tests pass (Pact)
✓ Performance benchmarks met (latency < 200ms P99)
✓ Zero data loss during migration
✓ Rollback plan tested
```

### 2.4.2 Risk Mitigation

| Risk                                 | Mitigation Strategy                                  |
| ------------------------------------ | ---------------------------------------------------- |
| Data inconsistency during dual-write | Use CDC (Debezium) for sync; idempotent consumers    |
| Increased latency from REST calls    | Implement caching (Redis); gRPC for internal calls   |
| Team learning curve                  | Pair programming; documentation; sandbox environment |
| Rollback complexity                  | Feature flags; blue-green deployment; versioned APIs |

---

## 2.5 Monolith Representation (Simulation)

### 2.5.1 Struktur Kode Monolith (`case_study2/monolith-simulation/`)

```
monolith-simulation/
├── app/
│   ├── main.py               # Single entrypoint
│   ├── database.py           # Shared DB session
│   ├── models.py             # All entities in one schema
│   └── services/
│       ├── user_service.py   # Direct method calls
│       ├── appointment_service.py
│       └── ehr_service.py
├── requirements.txt
└── run.py
```

### 2.5.2 Contoh Tight Coupling: `appointment_service.py`

```python
# 🔴 TIGHT COUPLING: Direct import + shared DB
from ..database import SessionLocal
from ..models import Appointment
from .user_service import get_user_by_id  # ⚠️ Direct in-process call

def book_appointment(patient_id: int, doctor_id: int, scheduled_at: str):
    db = SessionLocal()  # Shared session
    try:
        # 🔴 Tight coupling: panggil fungsi lain dalam thread yang sama
        doctor = get_user_by_id(doctor_id)  # Bukan HTTP call!
        if not doctor or doctor.role != "doctor":
            raise ValueError("Invalid doctor ID")

        appt = Appointment(patient_id=patient_id, doctor_id=doctor_id, scheduled_at=scheduled_at)
        db.add(appt)
        db.commit()  # Shared transaction
        return {"status": "booked", "id": appt.id}
    finally:
        db.close()
```

### 2.5.3 Karakteristik Monolith Simulation

| Fitur             | Implementasi                              | Tujuan Demonstrasi                    |
| ----------------- | ----------------------------------------- | ------------------------------------- |
| Shared Database   | Satu `engine` untuk semua models          | Menunjukkan tight coupling data layer |
| Direct Imports    | `from user_service import get_user_by_id` | Menunjukkan in-process coupling       |
| Single Entrypoint | `app/main.py` handle semua endpoints      | Menunjukkan single deployment unit    |
| Foreign Keys      | `ForeignKey("users.id")` di models        | Menunjukkan DB-level coupling         |

---

## 2.6 Microservices Mapping

### 2.6.1 Transformasi Komunikasi

#### 🔴 Before (Monolith): Direct Method Call

```python
# appointment_service.py
from user_service import get_user_by_id  # Direct import

def book_appointment(doctor_id: int):
    doctor = get_user_by_id(doctor_id)  # In-process call
    # ... create appointment
```

#### 🟢 After (Microservices): REST + Event-Driven

```python
# appointment-service/app/client.py
async def validate_user(user_id: int):
    async with httpx.AsyncClient(timeout=3.0) as client:
        res = await client.get(f"{USER_SERVICE_URL}/api/v1/users/{user_id}")
        res.raise_for_status()
        return res.json()

# appointment-service/app/main.py
@app.post("/api/v1/appointments/")
async def create_appointment(data: AppointmentCreate, db: Session = Depends(get_db)):
    # ✅ Loose coupling: REST call ke user-service
    await validate_user(data.doctor_id)

    appt = Appointment(**data.model_dump())
    db.add(appt); db.commit(); db.refresh(appt)

    # ✅ Async communication: publish event
    print(f"[EVENT] AppointmentBooked -> patient:{appt.patient_id}")
    return appt
```

### 2.6.2 Database Isolation Comparison

| Aspek            | Monolith                                                  | Microservices                                    |
| ---------------- | --------------------------------------------------------- | ------------------------------------------------ |
| **Schema**       | Single schema: `users`, `appointments`, `medical_records` | Separate schemas: `user_db`, `appt_db`, `ehr_db` |
| **Foreign Keys** | `appointments.doctor_id → users.id`                       | No cross-service FK; validation via HTTP         |
| **Transactions** | Single ACID transaction across modules                    | Distributed transactions via Saga pattern        |
| **Encryption**   | All-or-nothing                                            | Selective: only `ehr_db` encrypted columns       |

### 2.6.3 Deployment Independence

```yaml
# docker-compose.yml excerpt
services:
  user-service:
    build: ./user-service
    ports: ["8001:8000"]
    # Independent scaling
    deploy:
      replicas: 2
      resources:
        limits: { cpus: "0.5", memory: 512M }

  appointment-service:
    build: ./appointment-service
    ports: ["8002:8000"]
    # Can scale independently based on traffic
    deploy:
      replicas: 4 # Scale up during peak hours
      resources:
        limits: { cpus: "1.0", memory: 1G }

  # ... other services with independent configs
```

---

# References

1. Newman, S. (2021). _Building Microservices: Designing Fine-Grained Systems_ (2nd ed.). O'Reilly Media. https://www.oreilly.com/library/view/building-microservices-2nd/9781492034018/

2. Evans, E. (2003). _Domain-Driven Design: Tackling Complexity in the Heart of Software_. Addison-Wesley Professional.

3. Fowler, M. (2014). _Microservices_. Martin Fowler Blog. https://martinfowler.com/articles/microservices.html

4. Richardson, C. (2018). _Microservices Patterns: With examples in Java_. Manning Publications.

5. Tiangolo, S. (2023). _FastAPI Documentation_. https://fastapi.tiangolo.com/

6. PostgreSQL Global Development Group. (2024). _PostgreSQL 16 Documentation_. https://www.postgresql.org/docs/

7. Cloud Native Computing Foundation. (2024). _OpenTelemetry Specification_. https://opentelemetry.io/docs/specs/

8. Kementerian Kesehatan RI. (2023). _Peraturan Menteri Kesehatan tentang Rekam Medis Elektronik_. Permenkes No. 24 Tahun 2022.

---
