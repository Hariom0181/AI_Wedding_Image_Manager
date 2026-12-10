# VowLens — AI-Powered Wedding Photo Finder

**Tagline:** WANT PHOTOS? TAKE IT FROM HERE.

VowLens is an AI-powered wedding and event photo management system that helps guests find photographs in which they appear without manually searching through hundreds or thousands of images.

The system uses facial detection and facial recognition to identify faces in uploaded event photographs. Guests can scan an event-specific QR code, upload a selfie, and retrieve photographs that contain a face matching their selfie.

VowLens is being developed as a **B.Tech self-learning project**, with an initial focus on building a functional prototype and a foundation for future scalability.

---

## 1. Problem Statement

Wedding photographers often capture hundreds or thousands of photographs during an event. After the event, guests may have difficulty finding the photographs in which they appear.

Manually searching through an entire wedding gallery is time-consuming and inconvenient.

VowLens addresses this problem through AI-based face recognition. Instead of browsing the complete gallery, a guest uploads a selfie, and the system searches for visually matching faces across the selected event's indexed photographs.

## 2. Project Objective

The primary objectives of VowLens are:

- Automate face detection in wedding photographs.
- Generate numerical facial representations, known as face embeddings.
- Store and organize facial embeddings for efficient retrieval.
- Allow guests to access an event gallery through a QR code.
- Identify photographs containing a face similar to the guest's selfie.
- Display and allow guests to download their matching photographs.
- Provide photographers with an interface to create events and manage photo galleries.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Backend framework | Python, FastAPI |
| Database | SQLite |
| Database interaction | SQLAlchemy |
| Face detection | SCRFD through InsightFace |
| Face recognition | ArcFace through InsightFace |
| Model package | InsightFace `buffalo_l` |
| Model execution | ONNX Runtime (CPU) |
| Image processing | OpenCV, Pillow |
| Numerical operations | NumPy |
| Similarity measurement | Cosine similarity |
| QR code generation | Python `qrcode` |
| Frontend | HTML, CSS, JavaScript |
| UI framework | Bootstrap 5 |
| API communication | Fetch API |
| Version control | Git and GitHub |

---

## 4. System Architecture

VowLens consists of two primary web interfaces connected to a shared backend.

### 4.1 Guest Interface

The guest interface allows visitors to:

- Access an event through its QR code.
- Start a guest session.
- Upload a selfie.
- Receive feedback if the selfie is invalid or contains an unsuitable number of faces.
- Wait while the AI matching process runs.
- View photographs in which they have been identified.
- Download matching photographs.

### 4.2 Photographer Interface

The photographer interface provides tools to:

- Log in to the system.
- Create and manage wedding events.
- Generate event-specific QR codes.
- Upload event photographs.
- Monitor gallery processing status.
- Manage event photo collections.

### 4.3 Backend

The FastAPI backend acts as the central communication layer between both interfaces, the database, the storage system, and the AI processing engine.

It is responsible for:

- Authentication and authorization.
- Event management.
- Photo upload and validation.
- Guest session management.
- Scheduling AI processing tasks.
- Saving face embeddings.
- Performing event-specific face matching.
- Returning matching results to the guest interface.

### 4.4 Database and Storage

SQLite stores structured application data, including users, events, photographs, guest sessions, and facial embedding records.

The local filesystem stores uploaded photographs and other image files. Face embeddings are associated with the corresponding photograph and event through database records.

---

## 5. AI Model and Face Recognition Pipeline

The central AI functionality of VowLens is based on facial detection and facial recognition.

The system uses the InsightFace `buffalo_l` model package. Its face detection and recognition components are used to detect faces and generate facial embeddings.

The pipeline has two major stages:

1. Gallery indexing — processing photographs uploaded by the photographer.
2. Guest matching — comparing the guest's selfie against the previously indexed event photographs.

### 5.1 Face Detection Using SCRFD

SCRFD is used for detecting faces in photographs.

Face detection identifies the location of faces within an image. It provides the detected face regions and associated facial information needed by the subsequent recognition process.

A single wedding photograph may contain multiple people. Therefore, the system must be capable of detecting multiple faces in the same photograph.

For example, if a photograph contains five detectable faces, the AI pipeline can produce five separate face representations, subject to successful detection and embedding generation.

### 5.2 Facial Feature Extraction Using ArcFace

After a face is detected, the recognition component extracts its facial features and represents them as a numerical vector called a **face embedding**.

VowLens uses ArcFace-based facial recognition through InsightFace.

The generated embeddings are 512-dimensional vectors in the current implementation. They provide a numerical representation of facial characteristics that can be compared with other embeddings.

The embeddings are normalized before similarity comparison.

An important distinction:

- Face detection determines where a face is present.
- Face recognition generates a representation that can be compared with another face.
- Face matching determines whether two representations are sufficiently similar according to the configured matching threshold.

The system does not identify a person's real-world name. It searches for visually similar facial representations within the selected event gallery.

### 5.3 Face Embedding Storage

After processing a photograph, the generated embeddings are stored in the database.

Each embedding is associated with information such as:

- Event ID
- Photograph ID
- Face index within the photograph
- Recognition model name
- Embedding data

This association allows the matching system to identify not only a similar face but also the photograph in which that face was detected.

---

## 6. Photographer Workflow — Gallery Indexing

Before guests can search for their photographs, the photographer must create an event and upload its photographs.

The gallery indexing process works as follows:

**Step 1 — Create an event**

The photographer creates an event through the photographer interface. The system stores the event information in the database.

**Step 2 — Generate the event QR code**

An event-specific QR code is generated. Guests can use this code to access the corresponding event.

**Step 3 — Upload photographs**

The photographer selects multiple photographs from the gallery upload interface.

The frontend processes the selected files sequentially. Each photograph is uploaded through an individual HTTP request to the backend.

The backend upload endpoint accepts one photograph per request, validates it, saves it to event-specific storage, and creates its database record.

**Step 4 — Schedule AI processing**

After a successful upload, the backend schedules an AI processing task for that photograph using FastAPI background tasks.

**Step 5 — Detect faces and generate embeddings**

The AI processing service:

1. Retrieves the photograph record.
2. Resolves the photograph's storage path.
3. Checks that the image file exists.
4. Sends the photograph to the face embedding component.
5. Detects the available faces.
6. Generates facial embeddings for detected faces.
7. Stores the embeddings against the photograph record.

**Step 6 — Update processing status**

The photograph's processing status is updated according to the processing result.

The system uses statuses such as `processing`, `completed`, and `failed`.

The event gallery status is refreshed as photographs are processed.

**Step 7 — Make the gallery available**

When the event's photographs have completed processing successfully, the gallery can be marked ready for guest matching.

Photographs that fail processing are recorded with a failed status rather than being treated as successfully indexed.

---

## 7. Guest Workflow — Finding Matching Photographs

Once the photographer's gallery is indexed, guests can search for photographs in which they appear.

**Step 1 — Scan the QR code**

The guest scans the event-specific QR code and opens the guest interface for that event.

**Step 2 — Create a guest session**

The system creates a guest session associated with the selected event.

The session is used to manage the guest's selfie upload, matching progress, and results.

**Step 3 — Upload a selfie**

The guest uploads a selfie.

The system validates the uploaded image and checks whether a suitable face can be detected.

The current workflow expects one usable face in the selfie.

If the selfie is invalid or the required face cannot be detected, the system provides an appropriate error message and allows the guest to retry.

**Step 4 — Generate the selfie embedding**

The uploaded selfie is passed through the same face recognition pipeline used for gallery photographs.

The system detects the face and generates its normalized 512-dimensional embedding.

**Step 5 — Search the event gallery**

The guest's embedding is compared with the stored embeddings belonging to the selected event.

The matching process is event-specific. It does not intentionally search unrelated event galleries.

**Step 6 — Calculate similarity**

Cosine similarity is used to compare the guest embedding with stored face embeddings.

The similarity score indicates how closely two facial representations match.

The system applies a configured similarity threshold to determine which comparisons qualify as potential matches.

A similarity score is not a guarantee of identity. The threshold is an important parameter that must be evaluated using real photographs and different lighting, pose, and image-quality conditions.

**Step 7 — Collect matching photographs**

When a stored face embedding satisfies the matching condition, the associated photograph ID is collected.

Because a photograph may contain multiple detected faces, and multiple face records may point to the same photograph, duplicate photograph IDs are removed.

**Step 8 — Display results**

The guest interface displays the photographs associated with the matching face records.

The guest can view and download the available matching photographs.

If the gallery is not ready, the interface informs the guest that photographs are not yet available and allows them to return later.

---

## 8. Face Matching — Technical Explanation

The face matching process compares two numerical vectors.

Let:

- \(A\) represent the guest's normalized face embedding.
- \(B\) represent a stored normalized face embedding from the event gallery.

Cosine similarity measures the cosine of the angle between the two vectors.

For normalized vectors, it can be expressed as:

\[
\text{Similarity}(A,B)=A\cdot B
\]

A higher similarity score indicates greater similarity between the facial representations.

The system compares the guest embedding against the stored embeddings belonging to the selected event.

The matching decision is based on the configured threshold:

- Similarity meets the configured threshold: the comparison is considered a potential match.
- Similarity does not meet the threshold: the comparison is not accepted as a match.

The exact threshold should be documented alongside the implementation once its final value has been selected and validated.

The matching process also collects unique photograph IDs so that the same photograph is not displayed multiple times for the same guest.

---

## 9. Image Processing and Background Execution

VowLens separates photograph uploading from AI processing.

The photographer's frontend selects multiple images but uploads them sequentially, sending one image per request.

For every successfully uploaded photograph:

1. The backend validates and saves the image.
2. A photograph record is created.
3. An AI processing task is scheduled.
4. The processing service detects faces and generates embeddings.
5. The database is updated with the processing result.

The current processing implementation uses a shared processor and a threading lock around the photo-processing operation. This means that calls through this processing function are serialized within a single Python process.

Consequently, multiple uploaded photographs can be waiting for processing, but the AI processing operation is executed one photograph at a time within that process.

This is an important distinction:

- Multiple photographs can be selected and uploaded.
- Each photograph receives its own processing task.
- Each photograph can contain multiple faces.
- The current processing implementation does not execute these photo-processing operations concurrently within the same Python process.

FastAPI background tasks are suitable for the current prototype, but a dedicated job queue may be more appropriate as the project grows.

---

## 10. Application Status Management

The application uses status values to communicate the state of events, photographs, and guest sessions.

### Event statuses

| Status | Meaning |
|---|---|
| `created` | Event has been created. |
| `upload_pending` | Photographs are expected or being uploaded. |
| `processing` | Gallery photographs are being processed. |
| `ready` | Gallery is available for guest matching. |
| `failed` | Gallery processing has encountered a failure. |

### Guest session statuses

| Status | Meaning |
|---|---|
| `created` | Guest session has been created. |
| `processing` | Selfie matching is in progress. |
| `completed` | Matching has completed successfully. |
| `failed` | Matching has failed. |
| `expired` | Guest session has expired. |

These statuses help the frontend communicate progress and errors instead of leaving the guest uncertain about what is happening.

---

## 11. Error Handling and Validation

VowLens includes validation and error-handling mechanisms at different stages of the workflow.

Examples include:

- Checking whether an uploaded file is a supported image format.
- Validating image content rather than relying only on the filename extension.
- Checking whether the event exists.
- Verifying photographer ownership of an event.
- Checking whether the stored image file exists before processing.
- Handling cases where no usable face is detected.
- Handling unsuitable selfies containing multiple faces.
- Recording failed photo-processing operations.
- Recording guest matching failure reasons.
- Clearing previous failure information when a new processing attempt begins.
- Handling guest session expiration.
- Preventing the same photograph from appearing repeatedly in matching results.

These checks help make the application more reliable and provide meaningful feedback to users.

---

## 12. Current Project Scope

The initial prototype is designed to demonstrate the complete workflow:

- Photographer authentication and event management.
- Event-specific QR code generation.
- Multiple photograph selection and upload.
- Face detection and embedding generation.
- Embedding storage.
- Guest selfie upload.
- Event-specific face matching.
- Matching result display and photograph downloads.

The initial target gallery size is approximately **500–1,000 photographs**.

Larger galleries, such as 5,000–20,000 or more photographs, are part of the future scalability plan and will require performance testing and suitable infrastructure.

These are development targets, not claims of currently verified production capacity.

---

## 13. Current Limitations and Future Improvements

The current implementation is a prototype. Several improvements can be considered as development progresses.

### Future improvements

- Introduce a dedicated background job queue such as Celery or RQ.
- Support controlled parallel AI processing.
- Evaluate vector search solutions for larger galleries.
- Improve matching speed for events with large numbers of stored embeddings.
- Optimize image storage and retrieval.
- Add configurable matching thresholds and evaluate accuracy.
- Improve handling of difficult lighting, pose, occlusion, and low-resolution images.
- Add stronger monitoring and processing-retry mechanisms.
- Consider cloud object storage for larger galleries.
- Add deployment, backup, and recovery infrastructure.
- Conduct security and privacy reviews for biometric data handling.

---

## 14. Privacy and Security Considerations

VowLens processes facial images and biometric representations. These require careful handling.

The system should follow privacy-conscious practices, including:

- Restricting access to event galleries.
- Ensuring guests search only within the event they accessed.
- Protecting photographer and guest routes through appropriate authorization.
- Using secure guest session tokens and expiry mechanisms.
- Avoiding public exposure of uploaded selfies and private event photographs.
- Protecting stored face embeddings and other personal data.
- Defining appropriate retention and deletion policies.
- Obtaining appropriate consent before processing facial images.

A production deployment should undergo a thorough security and privacy review before handling real events at scale.

---

## 15. Project Status

**Project:** VowLens — AI-Powered Wedding Photo Finder  
**Development type:** B.Tech self-learning project  
**Development status:** Under development  
**Initial prototype target:** Approximately 500–1,000 photographs

The project is being developed incrementally, with a focus on understanding and implementing the complete system: frontend development, backend architecture, database management, AI-based face recognition, image processing, and user workflows.

---

## 16. Conclusion

VowLens demonstrates how computer vision and facial recognition can be integrated into a practical web application.

By combining face detection, facial embedding generation, cosine similarity matching, event-based organization, and QR-code access, the system aims to simplify the process of finding personal photographs from large wedding galleries.

The project also provides practical experience in integrating AI models with backend APIs, databases, image storage, and frontend applications.

**VowLens — WANT PHOTOS? TAKE IT FROM HERE.**