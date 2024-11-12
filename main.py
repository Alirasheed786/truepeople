import argparse
import sys
from pathlib import Path
from scraper import main


if __name__ == '__main__':
    # Create parser with description
    parser = argparse.ArgumentParser(
        description='Process an input file and write the results to an output file.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
        Examples:
        %(prog)s input.txt output.txt
        %(prog)s -i data/input.csv -o results/output.csv
        """
    )
    
    # Add arguments
    parser.add_argument(
        '-i', '--input',
        type=Path,
        required=True,
        help='Path to the input file to be processed'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=Path,
        required=True,
        help='Path to the output file where results will be written'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Process the files
    main(args.input, args.output)