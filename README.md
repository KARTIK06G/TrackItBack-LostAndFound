TrackItBack is an innovative, location-aware, and AI-powered Lost & Found web application designed to revolutionize campus item recovery through intelligent multimodal matching, precise geospatial tracking, and interactive community features. Built on a robust Flask backend with a secure SQLite database via SQLAlchemy, the platform replaces passive bulletin boards with automated, high-precision detection models to actively reconnect owners with their missing belongings.

At the heart of TrackItBack is a sophisticated Multimodal Fusion Matching Engine that calculates similarity scores between lost and found listings using three core dimensions:
Semantic Text Similarity employs Scikit-learn's TF-IDF Vectorization and Cosine Similarity algorithms to compare item titles and descriptions, identifying deep conceptual matches rather than relying on simple keyword overlap.
Visual Feature Matching downsamples uploaded photographs using Pillow and NumPy to extract spatial layouts and 24-bin RGB color histograms, comparing visual profiles via cosine distance without requiring heavy GPU processing.
Geographic Proximity utilizes the Haversine formula to measure exact real-world distances between GPS coordinates, applying a linear mathematical decay over a 3-kilometer search radius via interactive LeafletJS mapping.

The engine dynamically recalibrates these weights based on data availability, ensuring highly reliable outcomes even when images or geographic coordinates are missing. To optimize the system, an Automated Keyword Tagging System parses descriptions to classify items into structured taxonomies.

To secure the ecosystem and prevent fraud, a dynamic Trust Score Engine calculates user credibility, effectively locking out bad actors who attempt to submit false claims. Furthermore, the integrated Progressive Web App Service Worker ensures continuous offline capabilities and rapid asynchronous performance.

Once a match is flagged, users proceed through a structured Claim Management System, ending in a highly secure, OTP-verified handover process. To drive user engagement, a Gamification Engine rewards finders with experience points and tiered profile badges for successfully returning items.

Administrators maintain complete platform oversight via a dedicated Moderation Panel to review pending posts and monitor analytics. By combining a fully responsive dark-themed glassmorphism UI with advanced algorithmic data science, TrackItBack successfully merges modern web aesthetics with rigorous software engineering principles to deliver a superior, highly reliable lost and found application for modern college campus environments.
