from core.protocol_engine import ProtocolEngine


def main():
    engine = ProtocolEngine(protocol_file_path="data/protocols.json")

    engine.load_protocol("dna_extraction")
    engine.run_protocol()

    while True:
        user_input = input("\nChoose action: [retry / abort / exit]: ").strip().lower()

        if user_input == "retry":
            engine.retry_current_step()

        elif user_input == "abort":
            engine.abort_protocol()
            break

        elif user_input == "exit":
            break

        else:
            print("Invalid option. Please choose retry, abort, or exit.")


if __name__ == "__main__":
    main()
