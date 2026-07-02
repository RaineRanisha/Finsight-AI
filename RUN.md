# Terminal 1
cd python-service
source venv/bin/activate
uvicorn app:app --reload

# Terminal 2
cd server
npm run dev

# Terminal 3
cd client
npm run dev
