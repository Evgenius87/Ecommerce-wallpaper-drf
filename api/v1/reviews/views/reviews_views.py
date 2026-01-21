from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.exceptions import NotFound
from django.db import models
from rest_framework.response import Response
from api.v1.reviews.models.models import ReviewEntry, ModerationStatus
from api.v1.reviews.serializers.reviews_serializers import ReviewSerializer, CompanyReplySerializer
from api.v1.images.models import Images
from rest_framework.parsers import FormParser, MultiPartParser
from api.v1.storage.actions.upload_action import upload_file
import uuid


class ReviewCreateView(generics.CreateAPIView):
    """
    API view to create a new customer review.
    Allows any user to submit a review and upload up to 3 images.
    """
    queryset = ReviewEntry.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]
    parser_classes = (MultiPartParser, FormParser)
    
    def create(self, request, *args, **kwargs):
        """
        Handles the creation of a new review, including image upload and attachment.
        
        Args:
            request (HttpRequest): The request object containing review data and files.

        Returns:
            Response: JSON response with the created review data and HTTP 201 status.
        """
        # Get image files from the request
        image_files = request.FILES.getlist('uploaded_images')
        
        # Image count validation
        if len(image_files) > 3:
            return Response(
                {"uploaded_images": ["Maximum of 3 images allowed."]}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        print(f"images = {image_files}")
        
        image_ids = []
        
        # 1. Process images: upload to storage and create Images objects
        for image_file in image_files:
            try:
                # Upload file to storage
                file_url = upload_file(file=image_file)
                
                # Determine file extension and create unique name
                file_extension = image_file.content_type.split("/")[-1] if image_file.content_type else "jpg"
                image_name = f"{uuid.uuid4().hex[:12]}.{file_extension}"

                # Create Images object
                image_obj = Images.objects.create(
                    name=image_name,
                    url=file_url,
                    type=file_extension,
                    size=image_file.size
                )
                
                image_ids.append(image_obj.id)

            except Exception as e:
                # Return error if any image fails to process
                return Response(
                    {"error": f"Failed to process image: {str(e)}"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        print(f"image list  = {image_ids}")
        # 2. Prepare data for the review serializer
        data = request.data.dict()
        # Pass image IDs to the serializer which expects 'image_ids'
        data['image_ids'] = image_ids 

        # 3. Serialize, validate, and save the review
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        
        # The serializer's create method will attach images using image_ids
        review = serializer.save()
        
        # Return the response
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )


class ReviewListView(generics.ListAPIView):
    """
    List all approved reviews.
    Supports filtering by rating, city, search text, and images.
    Query parameters: ?rating=5&city=Kyiv&search=text&has_images=true&ordering=-created_at
    """
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """
        Filters and orders the queryset of approved, top-level reviews based on query parameters.
        """
        queryset = ReviewEntry.objects.filter(
            moderation_status=ModerationStatus.APPROVED,
            parent__isnull=True
        )

        rating = self.request.query_params.get("rating")
        city = self.request.query_params.get("city")
        has_images = self.request.query_params.get("has_images")
        search = self.request.query_params.get("search")
        ordering = self.request.query_params.get("ordering")

        if rating:
            queryset = queryset.filter(rating=rating)
        if city:
            queryset = queryset.filter(city__iexact=city)
        if has_images == "true":
            # Filter for reviews that have at least one attached image
            queryset = queryset.filter(uploaded_images__isnull=False).distinct()
        if search:
            queryset = queryset.filter(message__icontains=search)

        if ordering in ["rating", "-rating", "created_at", "-created_at"]:
            queryset = queryset.order_by(ordering)

        return queryset


class ReviewModerationListView(generics.ListAPIView):
    """
    List all reviews for moderation purposes (admin panel).
    Only accessible by admin users.
    Supports filtering by moderation status, rating, company replies, and search.
    """
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """
        Filters the queryset for moderation based on query parameters.
        """
        queryset = ReviewEntry.objects.all()

        moderation_status = self.request.query_params.get("moderation_status")
        rating = self.request.query_params.get("rating")
        is_company_reply = self.request.query_params.get("is_company_reply")
        search = self.request.query_params.get("search")
        ordering = self.request.query_params.get("ordering")

        if moderation_status in ModerationStatus.values:
            queryset = queryset.filter(moderation_status=moderation_status)
        if rating:
            queryset = queryset.filter(rating=rating)
        if is_company_reply == "true":
            queryset = queryset.filter(is_company_reply=True)
        elif is_company_reply == "false":
            queryset = queryset.filter(is_company_reply=False)
        if search:
            queryset = queryset.filter(message__icontains=search)

        if ordering in ["created_at", "-created_at", "rating", "-rating"]:
            queryset = queryset.order_by(ordering)

        return queryset


class ReviewDetailView(generics.RetrieveAPIView):
    """
    Retrieve a specific review by ID.
    """
    queryset = ReviewEntry.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "pk"


class ReviewDeleteView(generics.DestroyAPIView):
    """
    Delete a review.
    Only accessible by admin users.
    """
    queryset = ReviewEntry.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "pk"

class CompanyReplyView(generics.CreateAPIView):
    """
    API view for a company to reply to an existing review.
    Only accessible by admin users.
    """
    serializer_class = CompanyReplySerializer
    permission_classes = [permissions.IsAdminUser]

    def perform_create(self, serializer):
        """
        Sets parent, is_company_reply, and moderation_status before saving the reply.
        """
        parent_id = self.kwargs.get("pk")
        try:
            parent_review = ReviewEntry.objects.get(id=parent_id)
        except ReviewEntry.DoesNotExist:
            raise NotFound("Parent review not found.")

        serializer.save(
            parent=parent_review,
            is_company_reply=True,
            moderation_status=ModerationStatus.APPROVED,
        )
        
class ReviewHelpfulAddView(APIView):
    """
    Toggle helpful vote for a review.
    Only authenticated users can vote or remove their vote.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        """
        Adds or removes a user's helpful vote for a specific review.
        
        Args:
            request (HttpRequest): The request object.
            pk (int): The ID of the review to vote on.

        Returns:
            Response: JSON response indicating success/failure and updated helpful count.
        """
        review = generics.get_object_or_404(ReviewEntry, pk=pk)
        user = request.user

        if review.voted_users.filter(id=user.id).exists():
            # User has already voted → remove vote
            review.voted_users.remove(user)
            review.helpful_count = models.F("helpful_count") - 1
            review.save(update_fields=["helpful_count"])
            review.refresh_from_db()

            return Response(
                {
                    "message": "Your vote has been removed",
                    "helpful_count": review.helpful_count,
                    "user_has_voted": False,
                },
                status=status.HTTP_200_OK,
            )
        else:
            # Add a new vote
            review.voted_users.add(user)
            review.helpful_count = models.F("helpful_count") + 1
            review.save(update_fields=["helpful_count"])
            review.refresh_from_db()

            return Response(
                {
                    "message": "Review marked as helpful!",
                    "helpful_count": review.helpful_count,
                    "user_has_voted": True,
                },
                status=status.HTTP_201_CREATED,
            )

class ImageUploadView(generics.CreateAPIView):
    """
    Upload an image.
    Returns the uploaded image ID for use in reviews.
    Allows any user to upload images.
    """
    # Note: This view uses an ImagesSerializer which likely handles file processing 
    # differently than the new ReviewCreateView. This may be redundant or require review 
    # if the new file handling logic is adopted globally.
    queryset = Images.objects.all()
    # Assuming ImagesSerializer is still defined elsewhere
    # serializer_class = ImagesSerializer 
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        """
        Endpoint for uploading images.
        Returns the uploaded image ID for use in reviews.
        """
        # Placeholder for the original logic, assuming the serializer is defined 
        # (original file was missing the ImagesSerializer definition)
        serializer_class = self.get_serializer_class()
        serializer = serializer_class(data=request.data) 
        serializer.is_valid(raise_exception=True)
        
        # Save the image
        image = serializer.save()
        
        # Return response with image ID
        return Response(
            {
                "id": image.id,
                "name": image.name,
                "url": image.url,
                "message": "Image uploaded successfully"
            },
            status=status.HTTP_201_CREATED
        )
