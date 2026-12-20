; ModuleID = 'first-v1/v-before/emit.c'
source_filename = "first-v1/v-before/emit.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-unknown-linux-gnu"

@.str = private unnamed_addr constant [27 x i8] c"NewLang: assertion failed\0A\00", align 1
@stderr = external local_unnamed_addr global ptr, align 8

; Function Attrs: nounwind uwtable
define dso_local noundef i32 @main() local_unnamed_addr #0 {
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 1, i24 67587)
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 2, i24 67587)
  tail call fastcc void @nl_fn_14(i8 noundef zeroext 0, i24 139054)
  ret i32 0
}

; Function Attrs: nounwind uwtable
define internal fastcc void @nl_fn_14(i8 noundef zeroext range(i8 0, 3) %0, i24 range(i24 67587, 139055) %1) unnamed_addr #0 {
  %3 = lshr i24 %1, 8
  %4 = lshr i24 %1, 16
  %5 = tail call noalias dereferenceable_or_null(2) ptr @malloc(i64 noundef 2) #5
  %6 = icmp eq ptr %5, null
  br i1 %6, label %13, label %7

7:                                                ; preds = %2
  store i8 31, ptr %5, align 1, !tbaa !9
  %8 = getelementptr inbounds nuw i8, ptr %5, i64 1
  store i8 2, ptr %8, align 1, !tbaa !9
  %9 = load i16, ptr %5, align 1
  tail call void @free(ptr noundef nonnull %5) #6
  %10 = zext i16 %9 to i32
  %11 = shl nuw i32 %10, 16
  %12 = or disjoint i32 %11, 11776
  br label %13

13:                                               ; preds = %2, %7
  %14 = phi i32 [ %12, %7 ], [ 17302274, %2 ]
  %15 = lshr i32 %14, 16
  %16 = lshr i32 %14, 24
  %17 = trunc i32 %14 to i8
  %18 = icmp eq i8 %0, %17
  br i1 %18, label %22, label %19

19:                                               ; preds = %13
  %20 = load ptr, ptr @stderr, align 8, !tbaa !10
  %21 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %20) #7
  tail call void @abort() #8
  unreachable

22:                                               ; preds = %13
  %23 = lshr i32 %14, 8
  %24 = and i32 %23, 255
  %25 = and i24 %1, 255
  %26 = zext nneg i24 %25 to i32
  %27 = icmp eq i32 %24, %26
  br i1 %27, label %31, label %28

28:                                               ; preds = %22
  %29 = load ptr, ptr @stderr, align 8, !tbaa !10
  %30 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %29) #7
  tail call void @abort() #8
  unreachable

31:                                               ; preds = %22
  %32 = and i32 %15, 255
  %33 = and i24 %3, 255
  %34 = zext nneg i24 %33 to i32
  %35 = icmp eq i32 %32, %34
  br i1 %35, label %39, label %36

36:                                               ; preds = %31
  %37 = load ptr, ptr @stderr, align 8, !tbaa !10
  %38 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %37) #7
  tail call void @abort() #8
  unreachable

39:                                               ; preds = %31
  %40 = zext nneg i24 %4 to i32
  %41 = icmp eq i32 %16, %40
  br i1 %41, label %45, label %42

42:                                               ; preds = %39
  %43 = load ptr, ptr @stderr, align 8, !tbaa !10
  %44 = tail call i64 @fwrite(ptr nonnull @.str, i64 26, i64 1, ptr %43) #7
  tail call void @abort() #8
  unreachable

45:                                               ; preds = %39
  ret void
}

; Function Attrs: cold nofree noreturn nounwind
declare void @abort() local_unnamed_addr #1

; Function Attrs: mustprogress nofree nounwind willreturn allockind("alloc,uninitialized") allocsize(0) memory(inaccessiblemem: readwrite, errnomem: write)
declare noalias noundef ptr @malloc(i64 noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite)
declare void @free(ptr allocptr noundef captures(none)) local_unnamed_addr #3

; Function Attrs: nofree nounwind
declare noundef i64 @fwrite(ptr noundef readonly captures(none), i64 noundef, i64 noundef, ptr noundef captures(none)) local_unnamed_addr #4

attributes #0 = { nounwind uwtable "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { cold nofree noreturn nounwind "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nofree nounwind willreturn allockind("alloc,uninitialized") allocsize(0) memory(inaccessiblemem: readwrite, errnomem: write) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #4 = { nofree nounwind }
attributes #5 = { nounwind allocsize(0) }
attributes #6 = { nounwind }
attributes #7 = { cold }
attributes #8 = { cold noreturn nounwind }

!llvm.module.flags = !{!0, !1, !2}
!llvm.ident = !{!3}
!llvm.errno.tbaa = !{!4}

!0 = !{i32 8, !"PIC Level", i32 2}
!1 = !{i32 7, !"PIE Level", i32 2}
!2 = !{i32 7, !"uwtable", i32 2}
!3 = !{!"clang version 23.1.3 (https://github.com/llvm/llvm-project 0d261d1ca552c95a8f007e061c787ac7132fbcbc)"}
!4 = !{!5, !6, i64 0}
!5 = !{!"__libc_errno", !6, i64 0}
!6 = !{!"int", !7, i64 0}
!7 = !{!"omnipotent char", !8, i64 0}
!8 = !{!"Simple C/C++ TBAA"}
!9 = !{!7, !7, i64 0}
!10 = !{!11, !11, i64 0}
!11 = !{!"p1 _ZTS8_IO_FILE", !12, i64 0}
!12 = !{!"any pointer", !7, i64 0}
