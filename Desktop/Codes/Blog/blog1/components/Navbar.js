import React from 'react';
import Link from 'next/link';

// import React from 'react'

// import {
//     Table,
//     TableBody,
//     TableCaption,
//     TableCell,
//     TableHead,
//     TableHeader,
//     TableRow,
//   } from "@/components/ui/table"
  
// function navbar() {
//   return (
//     <div>
//       <Table>
//   <TableCaption>A list of your recent invoices.</TableCaption>
//   <TableHeader>
//     <TableRow>
//       <TableHead className="w-[100px]">Invoice</TableHead>
//       <TableHead>Status</TableHead>
//       <TableHead>Method</TableHead>
//       <TableHead className="text-right">Amount</TableHead>
//     </TableRow>
//   </TableHeader>
//   <TableBody>
//     <TableRow>
//       <TableCell className="font-medium">INV001</TableCell>
//       <TableCell>Paid</TableCell>
//       <TableCell>Credit Card</TableCell>
//       <TableCell className="text-right">$250.00</TableCell>
//     </TableRow>
//   </TableBody>
// </Table>

//     </div>
//   )
// }

// export default navbar

const Navbar=()=> {
    return (
        <nav className="bg-gray-800 p-4">
            <div className="container mx-auto flex justify-between items-center">
                <div className="text-white text-lg font-bold">
                    Shashanka Times
                </div>
                <div>
                    <Link href="/">
                        <pre><div className="text-white">Home</div></pre>
                    </Link>
                    <Link href="/about">
                        <pre><div className="text-white">About</div></pre>
                    </Link>
                    <Link href="/contact">
                        <div className="text-white">Contact</div>
                    </Link>
                </div>
            </div>
        </nav>
    );
}

export default Navbar;