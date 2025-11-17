from agents.budget_context7 import find_library_recommendations
from utils.logger import get_logger

# Get logger for main
logger = get_logger("main")

def main():
    """
    Main entry point for the Budget Context7 Agent.
    Takes user queries about library recommendations and returns JSON results.
    """
    logger.info("Budget Context7 Agent started")
    print("🎯 Budget Context7 - Library Recommendation Agent")
    print("=" * 60)
    print("Ask me which library/framework to use for your project!")
    print("(Type 'quit' to exit)")
    print()
    
    while True:
        try:
            # Get user input
            query = input("Your question: ").strip()
            
            # Check for exit condition
            if query.lower() in ['quit', 'exit', 'q']:
                logger.info("User exited the application")
                print("👋 Goodbye!")
                break
            
            # Skip empty queries
            if not query:
                logger.warning("Empty query received")
                print("Please enter a valid question.")
                continue
            
            print(f"\n🔍 Analyzing: {query}")
            print("⏳ Finding library recommendations...")
            print("-" * 60)
            
            logger.info(f"User query received: '{query}'")
            
            # Run the budget context7 agent
            result = find_library_recommendations(query)
            
            # Print the results
            print("📚 Library Recommendations (JSON):")
            print(result)
            print("-" * 60)
            print()
            
            logger.info("Results displayed to user")
            
        except KeyboardInterrupt:
            logger.info("Application interrupted by user (Ctrl+C)")
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            logger.error(f"Error occurred: {str(e)}", exc_info=True)
            print(f"\n❌ Error: {str(e)}")
            print("Please try again with a different question.\n")

if __name__ == "__main__":
    main()

