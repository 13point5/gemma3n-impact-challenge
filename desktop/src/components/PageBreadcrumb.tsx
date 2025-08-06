import React from "react";
import { ArrowLeft } from "lucide-react";
import { Link } from "@tanstack/react-router";
import { Button } from "./ui/button";
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from "./ui/breadcrumb";

export interface BreadcrumbItem {
  label: string;
  href?: string;
  isCurrentPage?: boolean;
}

interface PageBreadcrumbProps {
  items: BreadcrumbItem[];
  showBackButton?: boolean;
  backButtonHref?: string;
  className?: string;
}

export default function PageBreadcrumb({
  items,
  showBackButton = false,
  backButtonHref = "/",
  className = "",
}: PageBreadcrumbProps) {
  return (
    <div className={`flex items-center space-x-4 ${className}`}>
      {showBackButton && (
        <Link to={backButtonHref}>
          <Button variant="ghost" size="sm" className="mr-2 p-2">
            <ArrowLeft className="h-4 w-4" />
          </Button>
        </Link>
      )}

      <Breadcrumb>
        <BreadcrumbList className="text-lg">
          {items.map((item, index) => (
            <React.Fragment key={index}>
              <BreadcrumbItem>
                {item.isCurrentPage || !item.href ? (
                  <BreadcrumbPage className="text-lg font-semibold text-gray-900">
                    {item.label}
                  </BreadcrumbPage>
                ) : (
                  <BreadcrumbLink asChild>
                    <Link
                      to={item.href}
                      className="text-lg font-medium text-gray-600 hover:text-gray-900"
                    >
                      {item.label}
                    </Link>
                  </BreadcrumbLink>
                )}
              </BreadcrumbItem>
              {index < items.length - 1 && (
                <BreadcrumbSeparator className="text-gray-400" />
              )}
            </React.Fragment>
          ))}
        </BreadcrumbList>
      </Breadcrumb>
    </div>
  );
}
