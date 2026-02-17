import type { NextApiRequest, NextApiResponse } from 'next';

// Define TypeScript interfaces
interface ChatRequest {
  conversation_id?: number;
  message: string;
}

interface ToolCall {
  tool_name: string;
  parameters: Record<string, any>;
  result: any;
}

interface ChatResponse {
  conversation_id: number;
  response: string;
  tool_calls: ToolCall[];
}

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse<ChatResponse | { error: string }>
) {
  // Only allow POST requests
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  try {
    const { userId } = req.query;
    const { conversation_id, message }: ChatRequest = req.body;

    // Validate inputs
    if (!userId || typeof userId !== 'string') {
      return res.status(400).json({ error: 'Invalid user ID' });
    }

    if (!message || typeof message !== 'string') {
      return res.status(400).json({ error: 'Message is required' });
    }

    // Forward the request to the backend service
    const backendResponse = await fetch(`${process.env.BACKEND_URL || 'http://localhost:8000'}/api/${userId}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        conversation_id,
        message,
      }),
    });

    if (!backendResponse.ok) {
      const errorData = await backendResponse.text();
      console.error('Backend error:', errorData);
      return res.status(backendResponse.status).json({ 
        error: `Backend service error: ${errorData}` 
      });
    }

    const data: ChatResponse = await backendResponse.json();
    res.status(200).json(data);
  } catch (error) {
    console.error('API route error:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
}