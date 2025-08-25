import numpy as np
from face_recog.pipeline import cosine_similarity

def test_cosine_similarity_basic():
    a = np.array([1,0,0], dtype=float)
    b = np.array([1,0,0], dtype=float)
    c = np.array([0,1,0], dtype=float)
    assert cosine_similarity(a,b) == 1.0
    assert abs(cosine_similarity(a,c)) < 1e-6
