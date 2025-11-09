import praw
import pandas as pd
import datetime
import time
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def reddit_scraper(subreddit_name, post_limit, sort_by='hot', time_filter='all', comment_limit=100, comment_depth=1):
    """
    Scrape posts and comments from a specified subreddit and save data to CSV files.
    
    Parameters:
    - subreddit_name (str): Name of the subreddit to scrape (without r/)
    - post_limit (int): Maximum number of posts to scrape (use None for Reddit's maximum)
    - sort_by (str): How to sort posts ('hot', 'new', 'top', 'rising', 'controversial')
    - time_filter (str): Time filter for 'top' and 'controversial' ('hour', 'day', 'week', 'month', 'year', 'all')
    - comment_limit (int): Maximum number of comments to scrape per post
    - comment_depth (int): How many levels of comments to retrieve (1 for top-level only)
    """
    try:
        # Initialize Reddit API
        reddit = praw.Reddit(
            client_id=os.getenv('REDDIT_CLIENT_ID'),
            client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
            user_agent=os.getenv('REDDIT_USER_AGENT', f'script:subreddit_scraper:v1.0 (by /u/{os.getenv("REDDIT_USERNAME", "username")})')
        )
        
        # Access the subreddit
        subreddit = reddit.subreddit(subreddit_name)
        
        # Get posts based on sort method
        if sort_by == 'hot':
            posts = subreddit.hot(limit=post_limit)
        elif sort_by == 'new':
            posts = subreddit.new(limit=post_limit)
        elif sort_by == 'top':
            posts = subreddit.top(time_filter=time_filter, limit=post_limit)
        elif sort_by == 'rising':
            posts = subreddit.rising(limit=post_limit)
        elif sort_by == 'controversial':
            posts = subreddit.controversial(time_filter=time_filter, limit=post_limit)
        else:
            raise ValueError("Invalid sort_by value. Choose from 'hot', 'new', 'top', 'rising', 'controversial'")
        
        # Create lists to store the post and comment data
        posts_data = []
        all_comments_data = []
        
        post_count = 0
        print(f"Starting to scrape posts from r/{subreddit_name}...")
        
        # Iterate through posts and extract data
        for post in posts:
            post_count += 1
            
            # Provide progress updates
            if post_count % 25 == 0:
                print(f"Processed {post_count} posts...")
            
            # Convert UTC timestamp to datetime
            post_date = datetime.datetime.fromtimestamp(post.created_utc)
            
            # Extract relevant data
            post_data = {
                'post_id': post.id,
                'title': post.title,
                'author': str(post.author),
                'score': post.score,
                'upvote_ratio': post.upvote_ratio,
                'num_comments': post.num_comments,
                'created_utc': post_date.strftime('%Y-%m-%d %H:%M:%S'),
                'permalink': f"https://www.reddit.com{post.permalink}",
                'url': post.url,
                'is_self': post.is_self,
                'selftext': post.selftext if post.is_self else '',
                'flair': post.link_flair_text if hasattr(post, 'link_flair_text') else ''
            }
            
            posts_data.append(post_data)
            
            # Fetch comments for this post
            # Setting comment_sort to 'best' to get the most relevant comments first
            post.comment_sort = 'best'
            post.comments.replace_more(limit=0)  # Skip "load more comments" links
            
            # Collect comments based on the specified depth
            comments_to_process = []
            if comment_depth == 1:
                # Only get top-level comments
                comments_to_process = list(post.comments)[:comment_limit]
            else:
                # Get comments up to the specified depth using comment forest
                post.comments.replace_more(limit=5)  # Replace some MoreComments objects
                comments_to_process = list(post.comments.list())[:comment_limit]
            
            # Process comments
            for comment in comments_to_process:
                try:
                    if not hasattr(comment, 'body'):
                        continue  # Skip non-comment objects (like MoreComments)
                    
                    comment_date = datetime.datetime.fromtimestamp(comment.created_utc)
                    comment_data = {
                        'comment_id': comment.id,
                        'post_id': post.id,  # Link comment to its post
                        'parent_id': comment.parent_id,  # t3_postid for top-level, t1_commentid for replies
                        'author': str(comment.author),
                        'body': comment.body,
                        'score': comment.score,
                        'created_utc': comment_date.strftime('%Y-%m-%d %H:%M:%S'),
                        'permalink': f"https://www.reddit.com{comment.permalink}",
                        'is_submitter': comment.is_submitter,  # Is commenter the post author
                        'depth': 0 if comment.parent_id.startswith('t3_') else comment.depth
                    }
                    all_comments_data.append(comment_data)
                except Exception as e:
                    print(f"Error processing comment: {e}")
                    continue
            
            # Add a small delay to be respectful to Reddit's servers
            # Adjust delay based on how many posts we're scraping
            delay = 0.2 if post_limit and post_limit <= 100 else 0.5
            time.sleep(delay)
        
        # Create DataFrames
        posts_df = pd.DataFrame(posts_data)
        comments_df = pd.DataFrame(all_comments_data) if all_comments_data else pd.DataFrame()
        
        # Create filenames with subreddit name and timestamp
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        posts_filename = f"{subreddit_name}_posts_{sort_by}_{timestamp}.csv"
        comments_filename = f"{subreddit_name}_comments_{sort_by}_{timestamp}.csv"
        
        # Save to CSV
        posts_df.to_csv(posts_filename, index=False, encoding='utf-8')
        if not comments_df.empty:
            comments_df.to_csv(comments_filename, index=False, encoding='utf-8')
        
        print(f"Successfully scraped {len(posts_data)} posts from r/{subreddit_name}")
        print(f"Posts data saved to {posts_filename}")
        
        if not comments_df.empty:
            print(f"Successfully scraped {len(all_comments_data)} comments")
            print(f"Comments data saved to {comments_filename}")
        
        return posts_df, comments_df
    
    except Exception as e:
        print(f"An error occurred: {e}")
        return None, None

if __name__ == "__main__":
    # Example usage
    subreddit_name = input("Enter subreddit name (without r/): ")
    
    post_limit_input = input("Enter maximum number of posts to scrape (press Enter for no limit): ")
    if post_limit_input.strip():
        post_limit = int(post_limit_input)
        if post_limit > 1000:
            print("Warning: Large requests may take a long time and could hit Reddit's API limits")
            confirm = input("Continue with this large request? (y/n): ")
            if confirm.lower() != 'y':
                print("Operation cancelled. Please try again with a smaller limit.")
                exit()
    else:
        post_limit = None
        print("No limit set. Will attempt to retrieve as many posts as Reddit allows.")
    
    sort_options = ['hot', 'new', 'top', 'rising', 'controversial']
    print("Sort options:", ", ".join(sort_options))
    sort_by = input("How to sort posts: ")
    
    time_filter = 'all'
    if sort_by in ['top', 'controversial']:
        time_options = ['hour', 'day', 'week', 'month', 'year', 'all']
        print("Time filter options:", ", ".join(time_options))
        time_filter = input("Enter time filter: ")
    
    comment_limit_input = input("Enter maximum number of comments to scrape per post (press Enter for 100): ")
    comment_limit = int(comment_limit_input) if comment_limit_input.strip() else 100
    
    comment_depth_input = input("Enter comment depth (1 for top-level only, >1 for nested, press Enter for 1): ")
    comment_depth = int(comment_depth_input) if comment_depth_input.strip() else 1
    
    reddit_scraper(subreddit_name, post_limit, sort_by, time_filter, comment_limit, comment_depth)