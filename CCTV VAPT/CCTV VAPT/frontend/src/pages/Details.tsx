import React, { useEffect, useState } from 'react';
import axios from 'axios';

interface Detail {
  _id: string;
  ip_address: string;
  port: number;
  country: string;
  city: string;
  vuln_count: number;
  latitude?: number;
  longitude?: number;
  vulnerabilities?: string[];
}

const Details: React.FC = () => {
  const [details, setDetails] = useState<Detail[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDetails = async () => {
      try {
        const response = await axios.get('/api/v1/details');
        setDetails(response.data.items);
      } catch (err) {
        setError('Failed to fetch details');
        console.error('Error fetching details:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchDetails();
  }, []);

  if (loading) {
    return <div className="p-6">Loading details...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-500">{error}</div>;
  }

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Device Details</h1>
      <div className="overflow-x-auto">
        <table className="min-w-full bg-white border border-gray-300">
          <thead>
            <tr className="bg-gray-50">
              <th className="px-4 py-2 border-b text-left">IP Address</th>
              <th className="px-4 py-2 border-b text-left">Port</th>
              <th className="px-4 py-2 border-b text-left">Country</th>
              <th className="px-4 py-2 border-b text-left">City</th>
              <th className="px-4 py-2 border-b text-left">Vuln Count</th>
            </tr>
          </thead>
          <tbody>
            {details.map((detail) => (
              <tr key={detail._id} className="hover:bg-gray-50">
                <td className="px-4 py-2 border-b">{detail.ip_address}</td>
                <td className="px-4 py-2 border-b">{detail.port}</td>
                <td className="px-4 py-2 border-b">{detail.country}</td>
                <td className="px-4 py-2 border-b">{detail.city}</td>
                <td className="px-4 py-2 border-b">{detail.vuln_count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Details;
