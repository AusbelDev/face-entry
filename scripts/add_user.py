import argparse
from face_recog.enroll import create_member_and_enroll

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--name", required=True)
    p.add_argument("--image", required=True)
    p.add_argument("--email", required=False)
    p.add_argument("--phone", required=False)
    args = p.parse_args()

    mid = create_member_and_enroll(args.name, args.email, args.phone, args.image)
    print(f"✅ Enrolled {args.name} with id={mid}")
