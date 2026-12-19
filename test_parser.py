from controller import process_entry, confirm_entry
from udhaar_reminder import generate_reminder


TEST_SENTENCES = [
    "Aaj 5 kilo chawal 1200 mein beche",
    "Bijli ka bill 3500 diya",
    "Ali ko 2 kilo cheeni udhaar di 400 ki",
    "Ali ne 200 wapas diye",
    "10 kilo cheeni 1500 mein mangwai",
    "Ali ko cheeni di"
]


def run_tests():
    for sentence in TEST_SENTENCES:
        print("\n" + "=" * 50)
        print("INPUT:", sentence)

        try:
            result = process_entry(sentence)

            print("OUTPUT:", result)

            if result["needs_follow_up"]:
                print(
                    "FOLLOW UP:",
                    result["follow_up_question"]
                )
            else:
                print("CONFIRMATION REQUIRED")

                confirmation = confirm_entry(
                    result,
                    confirmed=True
                )

                print("STATUS:", confirmation["status"])

        except Exception as error:
            print("ERROR:", error)


if __name__ == "__main__":
    run_tests()

    print("\nREMINDER TEST:")
    print(
        generate_reminder(
            "Ali",
            500,
            tone="friendly"
        )
    )
