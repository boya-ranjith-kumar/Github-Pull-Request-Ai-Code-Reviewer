from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from github_fetch import fetch_pr_details
from LLM_model import review_pr

app = FastAPI(title="AI Code Reviewer")

# Input given by the user should be in string
class PRRequest(BaseModel):
    pr_url: str

# output will be in string
class ReviewResponse(BaseModel):
    title: str
    author: str
    review: str

# To make sure that it is working
@app.get("/")
def root():
    return {"message": "GitHub PR AI Code Reviewer API is running Successfully"}

# Second end point when streamlit drops a PR link, this function triggers
@app.post("/review", response_model=ReviewResponse)
def review_pull_request(request: PRRequest):
    try:
        #it will send request to github_fetch file where it will extract code diff & details of file 
        pr_data = fetch_pr_details(request.pr_url)

        # it will overall fetched data to the LLM model 
        review = review_pr(pr_data)

        # return pr_name, owner name & summary of the code
        return ReviewResponse(
            title=pr_data["title"],
            author=pr_data["author"],
            review=review,
        )

    # if something happens in fetching PR details raise an error 
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
