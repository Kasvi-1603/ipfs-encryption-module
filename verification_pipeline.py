import numpy as np
import hashlib
import json
import time
def generate_embedding(dim=128, seed=None):
    """
    Simulates AI-generated biometric embeddings
    """
    if seed is not None:
        np.random.seed(seed)
    return np.random.rand(dim).tolist()

def cosine_similarity(vec1, vec2):
    v1, v2 = np.array(vec1), np.array(vec2)
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

FACE_THRESHOLD = 0.75

def verify_identity(registered_embedding, live_embedding):
    score = cosine_similarity(registered_embedding, live_embedding)
    verified = bool(score >= FACE_THRESHOLD)
    return round(score, 4), verified

voice_score = round(np.random.uniform(0.6, 0.95), 4)
doc_score = round(np.random.uniform(0.6, 0.95), 4)


def fuse_scores(face, voice, doc):
    return 0.4 * face + 0.35 * voice + 0.25 * doc

def build_verification_record(face_score, voice_score, doc_score):
    final_score = fuse_scores(face_score, voice_score, doc_score)
    verified = final_score >= 0.75

    return {
        "faceScore": float(face_score),
        "voiceScore": float(voice_score),
        "docScore": float(doc_score),
        "finalScore": round(final_score, 4),
        "verified": bool(verified),
        "timestamp": int(time.time())
    }


def hash_verification_record(record):
    record_str = json.dumps(record, sort_keys=True)
    return hashlib.sha256(record_str.encode()).hexdigest()

def build_blockchain_payload(record_hash, verified, timestamp):
    return {
        "identityProofHash": record_hash,
        "verified": verified,
        "timestamp": timestamp
    }
previous_hashes = set()

def detect_replay(record_hash):
    if record_hash in previous_hashes:
        return True
    previous_hashes.add(record_hash)
    return False

if __name__ == "__main__":
    # Simulate registered vs live embeddings
    registered_face = generate_embedding(seed=1)
    live_face = generate_embedding(seed=2)

    face_score, verified = verify_identity(registered_face, live_face)

    record = build_verification_record(face_score, voice_score, doc_score)

    record_hash = hash_verification_record(record)

    payload = build_blockchain_payload(
        record_hash,
        verified,
        record["timestamp"]
    )

    if detect_replay(record_hash):
        print("Replay attack detected. Identity rejected.")
    else:
        print("Verification successful.")
        print("Blockchain Payload:")
        print(json.dumps(payload, indent=4))
