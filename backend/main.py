from fastapi import FastAPI

app = FastAPI(title="Grovyn Marketplace API")

@app.get("/")
async def root():
    return {"message": "Welcome to Grovyn Marketplace API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
